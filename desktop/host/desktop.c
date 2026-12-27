// Common Linux harness. All stopwatch logic, typography, dirty rows and panel
// pixels live in the two language implementations. No watch state lives here.
#define _POSIX_C_SOURCE 200809L
#include <SDL3/SDL.h>
#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <errno.h>

enum { SIDE=466, COUNT=SIDE*SIDE, SIZE=530 };
enum Mode { GUI, TRACE, BENCH, CLOCK_TEST };
struct Event { uint64_t us; int32_t value; };
static enum Mode mode;
static SDL_Window *window;
static SDL_Surface *face;
static bool observe, first = true;
static int battery = 63;
static uint64_t deadline;
static uint16_t cover[COUNT];
static uint64_t ns(clockid_t which) {
    struct timespec t;
    if (clock_gettime(which,&t)) abort();
    return (uint64_t)t.tv_sec*1000000000 + t.tv_nsec;
}
uint64_t sw_ns(void) { return ns(CLOCK_MONOTONIC); }
static void error(const char *what) {
    fprintf(stderr,"%s: %s\n",what, SDL_GetError());
    exit(2);
}
int32_t sw_init(const char *title, const char *arg) {
    if (!strcmp(arg,"--trace")) return mode=TRACE;
    if (!strcmp(arg,"--bench")) return mode=BENCH;
    if (!strcmp(arg,"--clock")) return mode=CLOCK_TEST;
    observe=!strcmp(arg,"--observe");
    if (*arg && !observe) {
        fputs("Left or Space: start / pause. Right or L: lap / reset. Hold Right at zero for battery. Esc: quit.\n"
              "Options: --observe --trace --bench --clock. STOPWATCH_BATTERY=0..100 or none (default 63, simulated).\n",stderr);
        exit(strcmp(arg,"--help") ? 2 : 0);
    }
    const char *env=getenv("STOPWATCH_BATTERY");
    if (env) {
        char *end;
        long v=strtol(env,&end,10);
        if (!strcmp(env,"none")) battery=-1;
        else if (end!=env && !*end && v>=0 && v<=100) battery=(int)v;
        else { fputs("Invalid STOPWATCH_BATTERY\n",stderr); exit(2); }
    }
    if (!SDL_Init(SDL_INIT_VIDEO)) error("SDL video");
    window=SDL_CreateWindow(title,SIZE,SIZE,0);
    if (!window) error("window");
    face=SDL_CreateSurface(SIZE,SIZE,SDL_PIXELFORMAT_XRGB8888);
    if (!face) error("surface");
    SDL_FillSurfaceRect(face,NULL,0x13181e);
    for (int y=0; y<SIDE; y++) for (int x=0; x<SIDE; x++) {
        float c=233.5f-hypotf(x-232.5f,y-232.5f);
        cover[y*SIDE+x]=(uint16_t)roundf(fmaxf(0,fminf(1,c))*65535);
    }
    return mode=GUI;
}
void sw_close(void) {
    if (window) { SDL_DestroySurface(face); SDL_DestroyWindow(window); SDL_Quit(); }
}
static int trace_event(struct Event *ev) {
    char line[128],op=0;
    if (!fgets(line,sizeof line,stdin)) return 0;
    int fields=sscanf(line," %c %"SCNu64" %"SCNd32,&op,&ev->us,&ev->value);
    if (!op || !strchr("ABTPFZ",op) || (op!='Z' && fields<2) ||
        (strchr("TPF",op) && fields<3) ||
        (op=='F' && (ev->value< -1 || ev->value>100))) {
        fputs("Bad trace event\n",stderr); exit(2);
    }
    return op;
}
static int clock_event(struct Event *ev) {
    // Real elapsed intervals. Bracket each monotonic timestamp with RAW reads.
    static int step=0;
    if (step>20) return 0;
    if (!step) deadline=sw_ns();
    struct timespec until={deadline/1000000000,deadline%1000000000};
    while (clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&until,NULL)==EINTR) {}
    uint64_t lo=ns(CLOCK_MONOTONIC_RAW);
    ev->us=sw_ns()/1000;
    uint64_t hi=ns(CLOCK_MONOTONIC_RAW);
    int op=(step==0 || step==6 || step==8 || step==20) ? 'A' : 'T';
    printf("%d %c %"PRIu64" %"PRIu64" %"PRIu64" ",step,op,lo,hi,ev->us);
    deadline+=500000000;
    step++;
    return op;
}
static bool handle(SDL_Event *e) {
    return e->type!=SDL_EVENT_QUIT && e->type!=SDL_EVENT_WINDOW_CLOSE_REQUESTED &&
           !(e->type==SDL_EVENT_KEY_DOWN && e->key.key==SDLK_ESCAPE);
}
int32_t sw_next(struct Event *ev) {
    *ev=(struct Event){0};
    if (mode==TRACE) return trace_event(ev);
    if (mode==CLOCK_TEST) return clock_event(ev);
    SDL_Event e;
    uint64_t now=sw_ns()/1000;
    // Sample promptly on an edge, then revisit held keys before their debounce
    // deadline. Present at the firmware's nominal 20 ms interval.
    static uint64_t settle;
    static int last;
    if (deadline>now) {
        int ms=(int)((deadline-now+999)/1000);
        if (now<settle && ms>3) ms=3;
        if (SDL_WaitEventTimeout(&e,ms) && !handle(&e)) return 0;
    }
    while (SDL_PollEvent(&e)) if (!handle(&e)) return 0;
    const bool *keys=SDL_GetKeyboardState(NULL);
    ev->value=(keys[SDL_SCANCODE_LEFT] || keys[SDL_SCANCODE_SPACE]) |
              ((keys[SDL_SCANCODE_RIGHT] || keys[SDL_SCANCODE_L])<<1);
    ev->us=sw_ns()/1000;
    if (last!=ev->value) { settle=ev->us+16000; last=ev->value; }
    if (ev->us<deadline) return 'P';
    if (!deadline || deadline+20000<=ev->us) deadline=ev->us;
    deadline+=20000;
    return 'G';
}
int32_t sw_battery(void) { return battery; }
void sw_report(uint64_t total,int32_t running,uint32_t laps,uint64_t lap,int32_t screen,
               const uint8_t *label,size_t n) {
    if (mode==GUI && !observe) return;
    printf("%"PRIu64" %d %u %"PRIu64" %d %.*s\n",total,running,laps,lap,screen,(int)n,label);
    fflush(stdout);
}
static unsigned blend(unsigned f,unsigned b,unsigned a) { return (f*a+b*(65535-a)+32767)/65535; }
void sw_frame(const uint16_t *fb,size_t len,int32_t visible) {
    if (len!=COUNT) abort();
    if (mode==TRACE) {
        static const uint16_t blank[SIDE]={0};
        if (visible) { if (fwrite(fb,2,COUNT,stdout)!=COUNT) exit(2); }
        else for (int y=0;y<SIDE;y++) if (fwrite(blank,2,SIDE,stdout)!=SIDE) exit(2);
        fflush(stdout); return;
    }
    // Match original/examples/preview.rs. Outside the round panel is charcoal.
    for (int y=0; y<SIDE; y++) {
        uint32_t *row=(uint32_t *)((uint8_t*)face->pixels+(y+32)*face->pitch)+32;
        for (int x=0; x<SIDE; x++) {
            unsigned a=cover[y*SIDE+x];
            if (!a) continue;
            unsigned c=visible ? SDL_Swap16BE(fb[x*SIDE+465-y]) : 0;
            unsigned r=(c>>11)*255/31, g=((c>>5)&63)*255/63, b=(c&31)*255/31;
            if (a!=65535) { r=blend(r,19,a); g=blend(g,24,a); b=blend(b,30,a); }
            row[x]=(r<<16)|(g<<8)|b;
        }
    }
    SDL_Surface *dst=SDL_GetWindowSurface(window);
    if (!dst) error("get surface");
    int side=dst->w<dst->h ? dst->w : dst->h;
    SDL_Rect rect={(dst->w-side)/2,(dst->h-side)/2,side,side};
    SDL_FillSurfaceRect(dst,NULL,SDL_MapSurfaceRGB(dst,19,24,30));
    if (!SDL_BlitSurfaceScaled(face,NULL,dst,&rect,SDL_SCALEMODE_NEAREST) ||
        !SDL_UpdateWindowSurface(window)) error("present");
    if (first && observe) { printf("READY %"PRIu64"\n",sw_ns()); fflush(stdout); }
    first=false;
}
void sw_result(uint64_t controls_ns,uint64_t frames_ns,uint64_t checksum,
               const uint16_t *fb,size_t len) {
    uint64_t sum=0;
    for (size_t i=0;i<len;i++) sum+=fb[i];
    printf("%"PRIu64" %"PRIu64" %"PRIu64" %"PRIu64"\n",controls_ns,frames_ns,checksum,sum);
}
// Coalesce redundant desktop presents while the display is static.
int32_t sw_due(uint64_t total,int32_t running,uint32_t laps,int32_t screen) {
    static uint64_t prev_cs=UINT64_MAX;
    static int32_t prev_run, prev_screen;
    static uint32_t prev_laps;
    uint64_t cs=total/10000;
    if (cs==prev_cs && running==prev_run && laps==prev_laps && screen==prev_screen) return 0;
    prev_cs=cs; prev_run=running; prev_laps=laps; prev_screen=screen;
    return 1;
}
