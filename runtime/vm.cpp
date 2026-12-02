#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>

static const unsigned char MAGIC[] = {'G','R','E','T','B','C','0','1'};

static uint32_t read_u32(const std::vector<unsigned char>& data, size_t& pos) {
    if (pos + 4 > data.size()) throw std::runtime_error("truncated string length");
    uint32_t value = 0;
    for (int i = 0; i < 4; ++i) value |= uint32_t(data[pos++]) << (8 * i);
    return value;
}

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "Usage: gret-vm <file.grbc>\n";
        return 2;
    }
    try {
        std::ifstream file(argv[1], std::ios::binary);
        if (!file) throw std::runtime_error("cannot open bytecode file");
        std::vector<unsigned char> data((std::istreambuf_iterator<char>(file)), {});
        if (data.size() < sizeof(MAGIC) ||
            !std::equal(std::begin(MAGIC), std::end(MAGIC), data.begin()))
            throw std::runtime_error("invalid Gret bytecode header");
        size_t pos = sizeof(MAGIC);
        while (true) {
            if (pos >= data.size()) throw std::runtime_error("truncated Gret bytecode");
            unsigned char opcode = data[pos++];
            if (opcode == 0) {
                if (pos != data.size()) throw std::runtime_error("trailing data after bytecode end");
                return 0;
            }
            if (opcode != 1) throw std::runtime_error("unknown Gret bytecode opcode");
            uint32_t length = read_u32(data, pos);
            if (length > data.size() - pos) throw std::runtime_error("truncated string data");
            std::cout.write(reinterpret_cast<const char*>(data.data() + pos), length);
            std::cout.put('\n');
            pos += length;
        }
    } catch (const std::exception& error) {
        std::cerr << "Gret VM error: " << error.what() << '\n';
        return 1;
    }
}
