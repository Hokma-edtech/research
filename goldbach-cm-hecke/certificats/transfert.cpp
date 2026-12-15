#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Quad = std::array<int, 4>;
using Bit = std::uint8_t;

// Degrees in the verified annihilating polynomial over F_2.
constexpr std::array relation = {16, 18, 19, 20, 22, 25, 27, 31, 33, 34, 42, 45, 47, 51,
    52, 53, 55, 56, 58, 60, 61, 64, 65, 66, 68, 70, 71, 75, 76, 77, 78, 79,
    81, 82, 84, 86, 87, 91, 92, 93, 95, 99, 100, 101, 103, 104};
constexpr int degree = relation.back();
constexpr int periodStart = 5;  // a_s = (T^(s-3) φ)(1,1,1,1), so s starts at 8 here.
constexpr int period = 28;
constexpr int end = periodStart + degree - 1 + period;

class LocalStates {
public:
    explicit LocalStates(int prime) : prime_(prime), modulus_(prime * prime),
        inverse_(modulus_), id_(modulus_ * modulus_ * modulus_ * modulus_, -1) {
        for (int v = 1; v < modulus_; ++v) {
            for (int s = 1; s < modulus_; ++s) {
                if (v * s % modulus_ == 1) inverse_[v] = s;
            }
        }

        std::vector<Quad> representatives;
        for (int key = 0; key < static_cast<int>(id_.size()); ++key) {
            Quad v = tuple(key);
            auto first = first_unit(v);
            if (first != v.end() && *first == 1) {
                id_[key] = static_cast<int>(representatives.size());
                representatives.push_back(v);
            }
        }

        for (const Quad &v : representatives) {
            const auto [x, y, z, w] = v;
            const int a = (x + 2 * w) % modulus_;
            const int b = (x - 2 * w + 2 * modulus_) % modulus_;
            next.push_back({canonical({a, z, b, y}), canonical({b, z, a, y})});
            keep.push_back((x * x + 2 * y * y) % modulus_ != 0 &&
                (z * z + 4 * w * w) % modulus_ != 0);
        }
        root = canonical({1, 1, 1, 1});
    }

    std::vector<std::array<int, 2>> next;
    std::vector<Bit> keep;
    int root;

private:
    int prime_;
    int modulus_;
    std::vector<int> inverse_;
    std::vector<int> id_;

    Quad::const_iterator first_unit(const Quad &v) const {
        return std::find_if(v.begin(), v.end(), [&](int x) { return x % prime_ != 0; });
    }

    Quad tuple(int key) const {
        Quad v{};
        for (auto i = v.rbegin(); i != v.rend(); ++i) {
            *i = key % modulus_;
            key /= modulus_;
        }
        return v;
    }

    int canonical(Quad v) const {
        const auto first = first_unit(v);
        if (first == v.end()) throw std::logic_error("branch lost primitivity");
        const int scale = inverse_[*first];
        int key = 0;
        for (const int x : v) key = key * modulus_ + x * scale % modulus_;
        const int idx = id_[key];
        if (idx < 0) throw std::logic_error("missing projective representative");
        return idx;
    }
};
} // namespace

int main() {
    const LocalStates mod9(3), mod49(7);
    const std::size_t columns = mod49.next.size();
    const std::size_t states = mod9.next.size() * columns;
    const std::size_t root = mod9.root * columns + mod49.root;
    std::vector<Bit> value(states), nextValue(states), relationValue(states);
    std::array<Bit, end + 1> rootValues{};
    for (std::size_t x = 0; x < mod9.keep.size(); ++x) {
        if (mod9.keep[x]) std::copy(mod49.keep.begin(), mod49.keep.end(), value.data() + x * columns);
    }

    for (int j = 0; j <= end; ++j) {
        rootValues[j] = value[root];
        if (std::binary_search(relation.begin(), relation.end(), j)) {
            for (std::size_t index = 0; index < states; ++index) relationValue[index] ^= value[index];
        }
        if (j == end) break;
        for (std::size_t x = 0; x < mod9.next.size(); ++x) {
            const Bit *left = value.data() + mod9.next[x][0] * columns;
            const Bit *right = value.data() + mod9.next[x][1] * columns;
            Bit *target = nextValue.data() + x * columns;
            for (std::size_t y = 0; y < columns; ++y) {
                target[y] = left[mod49.next[y][0]] ^ right[mod49.next[y][1]];
            }
        }
        value.swap(nextValue);
    }

    const auto mismatches = std::count(relationValue.begin(), relationValue.end(), Bit{1});
    int periodMismatches = 0;
    for (int j = periodStart; j < periodStart + degree; ++j) {
        periodMismatches += rootValues[j] != rootValues[j + period];
    }
    bool seeds = true;
    for (int s : {6, 10, 18, 34}) {
        std::cout << "s=" << s << " parity=" << static_cast<int>(rootValues[s - 3]) << '\n';
        seeds = seeds && rootValues[s - 3] == 1;
    }
    std::cout << "projective states mod 9: " << mod9.next.size()
        << "\nprojective states mod 49: " << mod49.next.size()
        << "\nproduct states checked: " << states
        << "\nrecurrence degree: " << degree
        << "\nnonzero relation components: " << mismatches
        << "\nperiod seed mismatches: " << periodMismatches << '\n';
    return states == 148176000 && mismatches == 0 && periodMismatches == 0 && seeds ? 0 : 1;
}
