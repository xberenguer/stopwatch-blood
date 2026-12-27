// Linux Xtensa QEMU adapter only. Never linked into a bootable watch image.
// Addresses are supplied by the test loader, which maps the input image as
// a separate program segment. The four functions are called via CALLX8.
#include <stdint.h>

typedef struct { uint64_t elapsed, lap; uint32_t count, flags; } Sample;
typedef struct { Sample sample; int32_t percent; uint32_t mode; } Frame;
typedef struct { uint8_t reserved[2048]; uint32_t tile; } Rows;
_Static_assert(sizeof(Sample)==24 && sizeof(Frame)==32, "Unexpected sample layout");
_Static_assert(sizeof(Rows)==2052 && sizeof(void*)==4, "Unexpected ABI");
typedef uint32_t (*Inflate)(uint32_t,uint32_t,uint32_t,uint32_t,uint32_t);
typedef uint32_t (*Dirty)(const Sample*,const Sample*);
typedef void (*Paint)(const Rows*,uint16_t*,const uint8_t*,const Sample*,int32_t);
typedef void (*StepBlood)(void*,uint32_t,uint32_t,uint32_t,uint32_t,Sample*);
typedef void (*StepRust)(void*,uint64_t,uint64_t,Sample*);

// Function addresses in the order step, inflate, select, paint.
// The last word selects the ABI used to pass the two wide step inputs.
static uint32_t f[5];
static Rows rows;
static uint16_t guarded[7460] __attribute__((aligned(8)));
static uint8_t *const font=(uint8_t*)0x3fca0000;

// Linux Xtensa read(0) and write(1) use system calls 12 and 13.
static int transfer(int nr, void *p, uint32_t count) {
    while (count) {
        register int a2 __asm__("a2")=nr;
        register int a6 __asm__("a6")=nr-12;
        register void *a3 __asm__("a3")=p;
        register uint32_t a4 __asm__("a4")=count;
        __asm__ volatile("syscall" : "+r"(a2),"+r"(a3) : "r"(a6),"r"(a4) : "memory");
        if (a2<=0 || (uint32_t)a2>count) return 0;
        p=(uint8_t*)p+a2;
        count-=a2;
    }
    return 1;
}

static int controls(uint32_t n) {
    struct { volatile uint64_t pre; uint64_t state[14]; volatile uint64_t post; } box;
    box.pre=0x71889903;
    box.post=0xa653e001;
    for (unsigned j=0; j<14; j++) box.state[j]=0;
    for (unsigned j=0; j<n; j++) {
        uint64_t pair[2];
        struct { volatile uint64_t pre; Sample value; volatile uint64_t post; } out;
        out.pre=0x2537da5b;
        out.post=0x971ede34;
        if (!transfer(12,pair,16)) return 11;
        if (f[4]) ((StepRust)f[0])(box.state,pair[0],pair[1],&out.value);
        else ((StepBlood)f[0])(box.state,pair[0],pair[0]>>32,pair[1],pair[1]>>32,&out.value);
        if (box.pre!=0x71889903 || box.post!=0xa653e001 ||
            out.pre!=0x2537da5b || out.post!=0x971ede34) return 12;
        if (!transfer(13,&out.value,24)) return 13;
    }
    return 0;
}

static int inflate(void) {
    volatile uint8_t *guard=font-16;
    for (unsigned i=0; i<47259+32; ++i) guard[i]=0xa5;
    uint32_t n=((Inflate)f[1])((uint32_t)font,47259,0x3fc98000,824,0);
    if (n!=47259) return 21;
    for (unsigned i=0; i<16; ++i)
        if (guard[i]!=0xa5 || guard[16+47259+i]!=0xa5) return 22;
    return transfer(13,font,47259) ? 0 : 23;
}

static int selectors(uint32_t n) {
    Sample a,b;
    a.lap=b.lap=0;
    a.count=b.count=0;
    a.flags=b.flags=1;
    for (unsigned i=0; i<n; i++) {
        if (!transfer(12,&a.elapsed,8) || !transfer(12,&b.elapsed,8)) return 31;
        uint32_t result=((Dirty)f[2])(&a,&b);
        if (!transfer(13,&result,4)) return 32;
    }
    return 0;
}

static int paint(uint32_t n) {
    for (unsigned j=0; j<n; j++) {
        Frame frame;
        if (!transfer(12,&frame,sizeof frame)) return 41;
        for (unsigned i=0; i<30; i++) {
            rows.tile=i;
            guarded[1]=0x147c;
            guarded[7458]=0xd753;
            uint16_t *tile=guarded+2;
            ((Paint)f[3])(&rows,tile,font,&frame.sample,frame.percent);
            if (rows.tile!=i || guarded[1]!=0x147c || guarded[7458]!=0xd753) return 42;
            unsigned words=(i==29)?932:7456;
            for (unsigned k=words; k<7456; ++k) if (tile[k]!=0) return 43;
            if (!transfer(13,tile,2*words)) return 44;
        }
    }
    return 0;
}

int run(void) {
    if (!transfer(12,f,sizeof f)) return 1;
    for (;;) {
        uint32_t req[2];
        if (!transfer(12,req,sizeof req)) return 2;
        int rc;
        switch (req[0]) {
            case 0: return 0;
            case 1: rc=controls(req[1]); break;
            case 2: rc=inflate(); break;
            case 3: rc=selectors(req[1]); break;
            case 4: rc=paint(req[1]); break;
            default: return 3;
        }
        if (rc) return rc;
    }
}
