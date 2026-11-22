#pragma once
// C++17 mirror of Python TQueue (src/core_dsa/queue.py) — method names match for viva.

#include <cstddef>
#include <deque>
#include <optional>
#include <stdexcept>
#include <string>

namespace xclone {

class EmptyQueue : public std::runtime_error {
public:
    explicit EmptyQueue(const std::string& name)
        : std::runtime_error("EmptyQueue: " + name + " is empty") {}
};

template <typename T>
class TQueue {
public:
    explicit TQueue(std::string name) : name_(std::move(name)) {}

    // Append to tail. Time O(1). Space O(1) amortized.
    void enqueue(const T& item, std::optional<std::size_t> evict_if_full = std::nullopt) {
        items_.push_back(item);
        if (evict_if_full.has_value()) {
            while (items_.size() > *evict_if_full) {
                items_.pop_front();
            }
        }
    }

    // Remove and return head. Throws EmptyQueue. Time O(1).
    T dequeue() {
        if (items_.empty()) throw EmptyQueue(name_);
        T item = items_.front();
        items_.pop_front();
        return item;
    }

    // Read head without removal. Throws EmptyQueue. Time O(1).
    T peek() const {
        if (items_.empty()) throw EmptyQueue(name_);
        return items_.front();
    }

    [[nodiscard]] std::size_t size() const noexcept { return items_.size(); }
    [[nodiscard]] bool empty() const noexcept { return items_.empty(); }
    [[nodiscard]] const std::string& name() const noexcept { return name_; }

private:
    std::string name_;
    std::deque<T> items_;
};

}  // namespace xclone
