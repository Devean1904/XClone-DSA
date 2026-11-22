#pragma once
// C++17 mirror of Python AVLTree (src/core_dsa/avl.py).

#include <algorithm>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace xclone {

class AVLTree {
public:
    // Insert or update key's score, rebalancing. Time O(log n).
    void upsert(const std::string& key, double score) {
        if (key.empty()) return;
        bool created = false;
        root_ = insert(std::move(root_), key, score, created);
        if (created) ++size_;
    }

    // Score lookup. Time O(log n).
    [[nodiscard]] std::optional<double> get(const std::string& key) const {
        const Node* n = root_.get();
        while (n) {
            if (key < n->key) n = n->left.get();
            else if (key > n->key) n = n->right.get();
            else return n->score;
        }
        return std::nullopt;
    }

    // Top-k by score descending. Time O(n log n) collect+sort (demo-scale).
    [[nodiscard]] std::vector<std::pair<std::string, double>> top_k(int k) const {
        std::vector<std::pair<std::string, double>> all;
        inorder(root_.get(), all);
        std::sort(all.begin(), all.end(),
                  [](const auto& a, const auto& b) { return a.second > b.second; });
        if (static_cast<int>(all.size()) > k) all.resize(static_cast<std::size_t>(k));
        return all;
    }

    [[nodiscard]] int height() const { return h(root_.get()); }
    [[nodiscard]] std::size_t size() const noexcept { return size_; }

private:
    struct Node {
        std::string key;
        double score = 0.0;
        int height = 1;
        std::unique_ptr<Node> left;
        std::unique_ptr<Node> right;
    };

    static int h(const Node* n) { return n ? n->height : 0; }

    static void update(Node* n) { n->height = 1 + std::max(h(n->left.get()), h(n->right.get())); }

    static int bf(const Node* n) { return h(n->left.get()) - h(n->right.get()); }

    static std::unique_ptr<Node> rotate_right(std::unique_ptr<Node> y) {
        std::unique_ptr<Node> x = std::move(y->left);
        y->left = std::move(x->right);
        update(y.get());
        x->right = std::move(y);
        update(x.get());
        return x;
    }

    static std::unique_ptr<Node> rotate_left(std::unique_ptr<Node> x) {
        std::unique_ptr<Node> y = std::move(x->right);
        x->right = std::move(y->left);
        update(x.get());
        y->left = std::move(x);
        update(y.get());
        return y;
    }

    static std::unique_ptr<Node> insert(std::unique_ptr<Node> node, const std::string& key,
                                        double score, bool& created) {
        if (!node) {
            created = true;
            auto n = std::make_unique<Node>();
            n->key = key;
            n->score = score;
            return n;
        }
        if (key < node->key) node->left = insert(std::move(node->left), key, score, created);
        else if (key > node->key) node->right = insert(std::move(node->right), key, score, created);
        else {
            node->score = score;
            return node;
        }
        update(node.get());
        const int balance = bf(node.get());
        if (balance > 1) {
            if (key < node->left->key) return rotate_right(std::move(node));
            node->left = rotate_left(std::move(node->left));
            return rotate_right(std::move(node));
        }
        if (balance < -1) {
            if (key > node->right->key) return rotate_left(std::move(node));
            node->right = rotate_right(std::move(node->right));
            return rotate_left(std::move(node));
        }
        return node;
    }

    static void inorder(const Node* n, std::vector<std::pair<std::string, double>>& out) {
        if (!n) return;
        inorder(n->left.get(), out);
        out.emplace_back(n->key, n->score);
        inorder(n->right.get(), out);
    }

    std::unique_ptr<Node> root_;
    std::size_t size_ = 0;
};

}  // namespace xclone
