#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

static const unsigned char MAGIC[] = {'G','R','E','T','B','C','0','1'};

static uint32_t read_u32(const std::vector<unsigned char>& data, size_t& pos) {
    if (pos + 4 > data.size()) throw std::runtime_error("truncated instruction length");
    uint32_t value = 0;
    for (int i = 0; i < 4; ++i) value |= uint32_t(data[pos++]) << (8 * i);
    return value;
}

struct Number {
    long double value;
    bool floating;
};

class Calculator {
    const std::string& text;
    size_t pos = 0;

    void spaces() { while (pos < text.size() && std::isspace(static_cast<unsigned char>(text[pos]))) ++pos; }
    bool eat(char ch) { spaces(); if (pos < text.size() && text[pos] == ch) { ++pos; return true; } return false; }
    Number expression() {
        Number value = term();
        while (true) {
            if (eat('+')) { Number rhs = term(); value = {value.value + rhs.value, value.floating || rhs.floating}; }
            else if (eat('-')) { Number rhs = term(); value = {value.value - rhs.value, value.floating || rhs.floating}; }
            else return value;
        }
    }
    Number term() {
        Number value = unary();
        while (true) {
            if (eat('*')) { Number rhs = unary(); value = {value.value * rhs.value, value.floating || rhs.floating}; }
            else if (eat('/')) {
                Number rhs = unary();
                if (rhs.value == 0) throw std::runtime_error("division by zero");
                value = {value.value / rhs.value, true};
            } else if (eat('%')) {
                Number rhs = unary();
                if (rhs.value == 0) throw std::runtime_error("modulo by zero");
                long double rem = std::fmod(value.value, rhs.value);
                if (rem != 0 && ((rem < 0) != (rhs.value < 0))) rem += rhs.value;
                value = {rem, value.floating || rhs.floating};
            } else return value;
        }
    }
    Number unary() {
        if (eat('+')) return unary();
        if (eat('-')) { Number value = unary(); value.value = -value.value; return value; }
        return primary();
    }
    Number primary() {
        if (eat('(')) {
            Number value = expression();
            if (!eat(')')) throw std::runtime_error("missing ')' in calculation");
            return value;
        }
        spaces();
        size_t start = pos;
        bool dot = false;
        while (pos < text.size()) {
            char ch = text[pos];
            if (std::isdigit(static_cast<unsigned char>(ch))) ++pos;
            else if (ch == '.' && !dot) { dot = true; ++pos; }
            else break;
        }
        if (start == pos || text.substr(start, pos - start) == ".")
            throw std::runtime_error("expected number in calculation");
        std::string token = text.substr(start, pos - start);
        char* end = nullptr;
        long double value = std::strtold(token.c_str(), &end);
        if (!end || *end != '\0' || !std::isfinite(value))
            throw std::runtime_error("invalid numeric literal");
        return {value, dot};
    }
public:
    explicit Calculator(const std::string& source) : text(source) {}
    std::string run() {
        Number value = expression();
        spaces();
        if (pos != text.size()) throw std::runtime_error("unsupported token in calculation");
        std::ostringstream out;
        out << std::setprecision(15) << std::defaultfloat << value.value;
        std::string result = out.str();
        if (value.floating && result.find_first_of(".eE") == std::string::npos) result += ".0";
        return result;
    }
};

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
            if (opcode != 1 && opcode != 2 && opcode != 3 && opcode != 4) throw std::runtime_error("unknown Gret bytecode opcode");
            uint32_t length = read_u32(data, pos);
            if (length > data.size() - pos) throw std::runtime_error("truncated instruction data");
            std::string payload(reinterpret_cast<const char*>(data.data() + pos), length);
            pos += length;
            if (opcode == 1) std::cout << payload << '\n';
            else if (opcode == 2) std::cout << Calculator(payload).run() << '\n';
            else if (opcode == 4) {
                std::cout << payload << std::flush;
                std::string answer;
                if (!std::getline(std::cin, answer)) throw std::runtime_error("input ended before a response was received");
            } else {
                if (payload != "Click") throw std::runtime_error("invalid Gret button instruction");
                throw std::runtime_error("button(input(click)) requires the Gret Android native runtime; run the .grt source with the Python frontend on Android");
            }
        }
    } catch (const std::exception& error) {
        std::cerr << "Gret VM error: " << error.what() << '\n';
        return 1;
    }
}
