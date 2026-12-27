// Verify the 94 selector bytes by scoring all 256 choices in each row.
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <vector>

using Byte = std::uint8_t;
constexpr int Pool = 504;
constexpr int Code = 6940;
constexpr int Data = 844;
constexpr int Total = Code + Data;
using Raw = std::array<Byte, Total>;
Raw original;

bool read_watch(const char *path) {
    std::ifstream input(path, std::ios::binary | std::ios::ate);
    if (input.tellg() != 7872)
        return false;
    input.seekg(32);
    input.read(reinterpret_cast<char *>(original.data() + Code), Data);
    input.seekg(32 + Data + 8);
    input.read(reinterpret_cast<char *>(original.data()), Code);
    if (!input)
        return false;
    for (int pass = 0; pass < 3; ++pass)
        for (int i = Code + 665; i >= Code + 204; --i)
            original[i] = original[i] - original[i - 2] + 7;
    return true;
}
struct Event {
    unsigned prev;
    unsigned nib;
};
std::vector<Event> groups[94];
bool events(Raw raw) {
    unsigned prev = 0x3fcae000u - Total, state = 0;
    unsigned barriers = 0;
    raw[0] = static_cast<Byte>(raw[0] + (prev & 255));
    for (int i = 0; i < Total; i++) {
        if (i == Pool)
            state = 15;
        if (state < 16 && i >= (Pool) && i + 2 < Code &&
            ((raw[i] & 15) == 1 || (raw[i] & 15) == 5)) {
            unsigned d = (raw[i] & 15) == 1 ? ((i + 3) >> 2) << 8 : ((i >> 2) + 1) << 6;
            unsigned z = raw[i] + 256 * raw[i + 1] + 65536 * raw[i + 2] + d;
            raw[i] = z;
            raw[i + 1] = z >> 8;
            raw[i + 2] = z >> 16;
        }
        unsigned v = raw[i];
        if (state < 16 && i >= Pool && i < Code) {
            // Encode a barrier and its following memory access as a single
            // symbol. The byte index still counts the three barrier bytes.
            if (v == 192 && i + 3 < Code && raw[i + 1] == 32 && raw[i + 2] == 0) {
                i += 3;
                ++barriers;
                const unsigned b = raw[i], op = b & 15;
                if (op != 2 && op != 8 && op != 9)
                    return false;
                v = op == 2 ? b - 15 : b + 6;
                if (v > 255)
                    return false;
            } else if ((v & 15) == 3 || (v & 15) >= 14) {
                return false;
            }
        }
        for (int j = 0; j < 2; j++) {
            unsigned row = i < (Pool)  ? 72 + ((2 * i + j) & 7)
                           : i >= Code ? 86 + j + 2 * ((i + 8) / 512 % 4)
                                       : state;
            unsigned nib = (v >> (j * 4)) & 15;
            if (row >= 94)
                return false;
            groups[row].push_back({prev, nib});
            prev = (prev << 4) + nib;
            if (state < 16)
                state = nib;
            state += 16;
        }
        if (state >= 96 || state / 8 == 9)
            state &= 15;
        if ((v == 54 && i % 4 == 0) || (state == 32 && v == 0))
            state = 36;
    }
    return barriers == 171;
}
double score(int row, int a, int b) {
    Byte table[768] = {};
    std::uint32_t scale = 1;
    int length = 0;
    for (auto e : groups[row]) {
        Byte *p = table + ((e.prev >> a) & 15) * 32,
             *q = table + 512 + ((e.prev >> b) & 7) * 32;
        int node = 1;
        for (int j = 3; j >= 0; j--) {
            while (scale < 16777216) {
                scale <<= 8;
                length++;
            }
            unsigned bit = (e.nib >> j) & 1;
            unsigned idx = node * 2;
            unsigned z = p[idx], u = q[idx];
            unsigned cut = (scale / (8 * (z + p[idx + 1]) + 34)) *
                           (8 * z + 1 + (32 * u + 18) / (u + q[idx + 1] + 1));
            scale = bit ? scale - cut : cut;
            node = idx + bit;
            p[node] += p[node] != 255;
            q[node] += q[node] != 255;
        }
    }
    return length - std::log2(scale) / 8;
}
int main(int argc, char **argv) {
    if (argc != 3)
        return 2;
    if (!read_watch(argv[1]))
        return 2;
    if (!events(original))
        return 1;
    std::ifstream image(argv[2], std::ios::binary);
    image.seekg(32);
    for (int row = 0; row < 94; row++) {
        double best = 1e8;
        int id = 0;
        for (int trial = 0; trial < 256; trial++) {
            double x = score(row, trial & 15, trial >> 4);
            if (x < best) {
                best = x;
                id = trial;
            }
        }
        if (image.get() != id) {
            fprintf(stderr, "Selector %d does not match\n", row);
            return 1;
        }
    }
    puts("All 94 selectors independently matched.");
    return 0;
}
