#pragma once
// C++17 mirror of Python Graph (src/core_dsa/graph.py).

#include <algorithm>
#include <cstddef>
#include <queue>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace xclone {

class Graph {
public:
    // Ensure vertex exists. Time O(1).
    void add_vertex(int u) {
        out_.try_emplace(u);
        in_.try_emplace(u);
    }

    // Add directed edge u→v (both adjacency maps). Time O(1).
    void add_edge(int u, int v) {
        if (u == v) return;
        add_vertex(u);
        add_vertex(v);
        out_[u].insert(v);
        in_[v].insert(u);
    }

    // Remove edge u→v. Time O(1).
    void remove_edge(int u, int v) {
        if (auto it = out_.find(u); it != out_.end()) it->second.erase(v);
        if (auto it = in_.find(v); it != in_.end()) it->second.erase(u);
    }

    // Stable sorted neighbors. Time O(deg).
    [[nodiscard]] std::vector<int> neighbors(int u) const {
        std::vector<int> out;
        if (auto it = out_.find(u); it != out_.end()) {
            out.assign(it->second.begin(), it->second.end());
            std::sort(out.begin(), out.end());
        }
        return out;
    }

    [[nodiscard]] std::vector<int> in_neighbors(int u) const {
        std::vector<int> out;
        if (auto it = in_.find(u); it != in_.end()) {
            out.assign(it->second.begin(), it->second.end());
            std::sort(out.begin(), out.end());
        }
        return out;
    }

    [[nodiscard]] std::size_t degree(int u) const {
        if (auto it = out_.find(u); it != out_.end()) return it->second.size();
        return 0;
    }

    // BFS layer walk up to max_depth. Time O(V+E).
    [[nodiscard]] std::vector<int> bfs_depth(int u, int max_depth = 2) const {
        std::vector<int> visited;
        if (!out_.count(u)) return visited;
        std::unordered_set<int> seen{u};
        std::queue<std::pair<int, int>> q;
        q.push({u, 0});
        while (!q.empty()) {
            auto [node, d] = q.front();
            q.pop();
            visited.push_back(node);
            if (d >= max_depth) continue;
            for (int v : neighbors(node)) {
                if (seen.insert(v).second) q.push({v, d + 1});
            }
        }
        return visited;
    }

    // Common neighbors of a and b. Time O(deg).
    [[nodiscard]] std::vector<int> common_neighbors(int a, int b) const {
        const auto na = neighbors(a);
        const auto nb = neighbors(b);
        std::vector<int> out;
        std::set_intersection(na.begin(), na.end(), nb.begin(), nb.end(),
                              std::back_inserter(out));
        return out;
    }

    // Who-to-follow: 2-hop candidates ranked by common-neighbor count.
    // Time O(deg_u^2). Mirror of graph_svc.suggestions (Graph.bfs_depth+rank).
    [[nodiscard]] std::vector<std::pair<int, std::size_t>> suggestions(
        int u, std::size_t limit = 5) const {
        std::unordered_set<int> self;
        for (int v : neighbors(u)) self.insert(v);

        std::unordered_map<int, std::size_t> cand;
        for (int mid : neighbors(u)) {
            for (int c : neighbors(mid)) {
                if (c == u || self.count(c) != 0 || out_.count(c) == 0) continue;
                // Score = number of common neighbors between u and c (intersection size).
                std::size_t mutual = 0;
                for (int w : neighbors(u)) {
                    if (std::find(neighbors(c).begin(), neighbors(c).end(), w) !=
                        neighbors(c).end()) {
                        ++mutual;
                    }
                }
                cand[c] += mutual + 1;
            }
        }
        std::vector<std::pair<int, std::size_t>> ranked;
        for (const auto& [c, score] : cand) ranked.emplace_back(c, score);
        std::sort(ranked.begin(), ranked.end(), [](const auto& a, const auto& b) {
            if (a.second != b.second) return a.second > b.second;
            return a.first < b.first;
        });
        if (ranked.size() > limit) ranked.resize(limit);
        return ranked;
    }

    [[nodiscard]] std::size_t vertex_count() const noexcept { return out_.size(); }

    // Python graph_svc.follow → C++ add_edge. Convenience wrapper.
    void follow(int u, int v) { add_edge(u, v); }
    void unfollow(int u, int v) { remove_edge(u, v); }

private:
    std::unordered_map<int, std::set<int>> out_;
    std::unordered_map<int, std::set<int>> in_;
};

}  // namespace xclone
