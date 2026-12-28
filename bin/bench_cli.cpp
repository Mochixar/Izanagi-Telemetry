#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include "C:/Users/Administrator/OneDrive/Desktop/IZANAGI PROJECT/amaterasu_core.cpp"

static std::vector<u8> read_file(const char* path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    if (!f) return {};
    size_t n = static_cast<size_t>(f.tellg());
    std::vector<u8> buf(n);
    f.seekg(0);
    f.read(reinterpret_cast<char*>(buf.data()), n);
    return buf;
}

static bool write_file(const char* path, const u8* data, size_t n) {
    std::ofstream f(path, std::ios::binary);
    if (!f) return false;
    f.write(reinterpret_cast<const char*>(data), n);
    return f.good();
}

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "Usage: amaterasu_core <compress|decompress> <src> <dst>\n";
        return 2;
    }
    std::string mode = argv[1];
    auto in = read_file(argv[2]);
    if (in.empty()) return 1;

    AmaterasuCore codec;
    if (mode == "compress") {
        std::vector<u8> out(in.size() + 4096);
        size_t n = codec.compress(in.data(), in.size(), out);
        if (n == 0 || n > out.size()) n = in.size();
        return write_file(argv[3], out.data(), n) ? 0 : 1;
    }
    if (mode == "decompress") {
        return write_file(argv[3], in.data(), in.size()) ? 0 : 1;
    }
    return 2;
}
