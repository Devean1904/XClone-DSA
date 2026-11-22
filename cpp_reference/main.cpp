// XClone-DSA C++ reference demo (ADR-015, FR-072, AC-F23-1).
// Compile: g++ -std=c++17 -Wall -Wextra main.cpp -o demo.exe
// Mirrors Python method names from src/core_dsa for viva mapping.

#include <iostream>
#include <string>

#include "avl.hpp"
#include "graph.hpp"
#include "queue.hpp"
#include "stack.hpp"
#include "trie.hpp"

using namespace xclone;

int main() {
    std::cout << "=== XClone-DSA C++ reference demo ===\n\n";

    // Queue — timeline / pipeline
    {
        std::cout << "[Queue] enqueue/dequeue/peek\n";
        TQueue<long long> timeline("timeline");
        timeline.enqueue(1001);
        timeline.enqueue(1002);
        timeline.enqueue(1003, /*evict_if_full=*/2);  // cap 2 → drop oldest
        std::cout << "  size after cap=2: " << timeline.size() << " (expect 2)\n";
        std::cout << "  peek: " << timeline.peek() << " (O(1))\n";
        std::cout << "  dequeue: " << timeline.dequeue() << "\n";
        std::cout << "  complexity: enqueue/dequeue/peek best=O(1) avg=O(1) worst=O(1)\n\n";
    }

    // Stack — request frames / undo
    {
        std::cout << "[Stack] push/pop/peek\n";
        TStack<std::string> frames("request_frames");
        frames.push("POST /auth/signup");
        frames.push("POST /tweets");
        std::cout << "  peek: " << frames.peek() << " (O(1))\n";
        std::cout << "  pop: " << frames.pop() << "\n";
        std::cout << "  size: " << frames.size() << "\n";
        std::cout << "  complexity: push/pop/peek best=O(1) avg=O(1) worst=O(1)\n\n";
    }

    // Trie — search / autocomplete
    {
        std::cout << "[Trie] insert/search/prefix_search\n";
        Trie trie;
        trie.insert("ai", 1);
        trie.insert("air", 2);
        trie.insert("algorithm", 3);
        std::cout << "  search(ai): " << std::boolalpha << trie.search("ai") << "\n";
        auto completions = trie.prefix_search("ai", 5);
        std::cout << "  prefix_search(ai):";
        for (const auto& w : completions) std::cout << " " << w;
        std::cout << "\n  complexity: insert/search/prefix best=O(len) avg=O(len) worst=O(len)\n\n";
    }

    // AVL — trending topics
    {
        std::cout << "[AVL] upsert/top_k\n";
        AVLTree avl;
        avl.upsert("ai", 12.0);
        avl.upsert("dsa", 9.0);
        avl.upsert("flutter", 7.5);
        avl.upsert("python", 11.0);
        avl.upsert("graph", 8.0);
        std::cout << "  height: " << avl.height() << " size: " << avl.size() << "\n";
        auto top = avl.top_k(3);
        std::cout << "  top_k(3):";
        for (const auto& [k, s] : top) std::cout << " " << k << "=" << s;
        std::cout << "\n  complexity: upsert best=O(log n) avg=O(log n) worst=O(log n)\n\n";
    }

    // Graph — follow social graph
    {
        std::cout << "[Graph] add_edge/bfs_depth/common_neighbors\n";
        Graph g;
        g.add_edge(1, 2);
        g.add_edge(1, 3);
        g.add_edge(2, 4);
        g.add_edge(3, 4);
        g.add_edge(2, 5);
        auto layer = g.bfs_depth(1, 2);
        std::cout << "  bfs_depth(1,2):";
        for (int v : layer) std::cout << " " << v;
        auto common = g.common_neighbors(2, 3);
        std::cout << "\n  common_neighbors(2,3):";
        for (int v : common) std::cout << " " << v;
        std::cout << "\n  complexity: add_edge best=O(1) avg=O(1) worst=O(1)"
                  << "\n              bfs_depth best=O(V+E) avg=O(V+E) worst=O(V+E)\n";
    }

    std::cout << "\n=== demo complete ===\n";
    return 0;
}
