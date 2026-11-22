#pragma once
// C++17 mirror of Python Trie (src/core_dsa/trie.py).

#include <algorithm>
#include <cctype>
#include <cstddef>
#include <string>
#include <unordered_map>
#include <vector>

namespace xclone {

class Trie {
public:
    static constexpr std::size_t kPostingCap = 1000;

    // Insert word and append payload_id to posting list. Time O(len).
    void insert(const std::string& word, long long payload_id) {
        const std::string key = fold(word);
        if (key.empty()) return;
        Node* node = &root_;
        for (char ch : key) {
            auto it = node->children.emplace(ch, Node{}).first;
            node = &it->second;
        }
        auto& post = node->posting;
        bool present = false;
        for (long long id : post) {
            if (id == payload_id) {
                present = true;
                break;
            }
        }
        if (!present) {
            post.push_back(payload_id);
            if (post.size() > kPostingCap) {
                post.erase(post.begin());  // FIFO trim
            }
        }
        if (!node->is_end) {
            node->is_end = true;
            ++word_count_;
        }
    }

    // Exact match. Time O(len).
    [[nodiscard]] bool search(const std::string& word) const {
        const Node* n = walk(word);
        return n != nullptr && n->is_end;
    }

    // Completions under prefix (limit). Time O(len + out).
    [[nodiscard]] std::vector<std::string> prefix_search(const std::string& prefix,
                                                         std::size_t limit = 10) const {
        const Node* n = walk(prefix);
        std::vector<std::string> out;
        if (n == nullptr) return out;
        collect(n, fold(prefix), out, limit);
        return out;
    }

    // Posting list at prefix node. Time O(len + out).
    [[nodiscard]] std::vector<long long> postings(const std::string& prefix) const {
        const Node* n = walk(prefix);
        if (n == nullptr) return {};
        return n->posting;
    }

    [[nodiscard]] std::size_t word_count() const noexcept { return word_count_; }

private:
    struct Node {
        std::unordered_map<char, Node> children;
        std::vector<long long> posting;
        bool is_end = false;
    };

    static std::string fold(const std::string& s) {
        std::string out = s;
        for (char& c : out) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
        return out;
    }

    const Node* walk(const std::string& word) const {
        const Node* node = &root_;
        for (char ch : fold(word)) {
            auto it = node->children.find(ch);
            if (it == node->children.end()) return nullptr;
            node = &it->second;
        }
        return node;
    }

    void collect(const Node* node, const std::string& prefix, std::vector<std::string>& out,
                 std::size_t limit) const {
        if (out.size() >= limit) return;
        if (node->is_end) {
            out.push_back(prefix);
            if (out.size() >= limit) return;
        }
        // deterministic order
        std::vector<char> keys;
        keys.reserve(node->children.size());
        for (const auto& kv : node->children) keys.push_back(kv.first);
        std::sort(keys.begin(), keys.end());
        for (char ch : keys) {
            if (out.size() >= limit) return;
            collect(&node->children.at(ch), prefix + ch, out, limit);
        }
    }

    Node root_{};
    std::size_t word_count_ = 0;
};

}  // namespace xclone
