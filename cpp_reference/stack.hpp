#pragma once
// C++17 mirror of Python TStack (src/core_dsa/stack.py).

#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

namespace xclone {

class EmptyStack : public std::runtime_error {
public:
    explicit EmptyStack(const std::string& name)
        : std::runtime_error("EmptyStack: " + name + " is empty") {}
};

template <typename T>
class TStack {
public:
    explicit TStack(std::string name) : name_(std::move(name)) {}

    // Append onto top. Time O(1).
    void push(const T& item) { items_.push_back(item); }

    // Remove and return top. Throws EmptyStack. Time O(1).
    T pop() {
        if (items_.empty()) throw EmptyStack(name_);
        T item = items_.back();
        items_.pop_back();
        return item;
    }

    // Read top without removal. Throws EmptyStack. Time O(1).
    T peek() const {
        if (items_.empty()) throw EmptyStack(name_);
        return items_.back();
    }

    [[nodiscard]] std::size_t size() const noexcept { return items_.size(); }
    [[nodiscard]] bool empty() const noexcept { return items_.empty(); }
    [[nodiscard]] const std::string& name() const noexcept { return name_; }

private:
    std::string name_;
    std::vector<T> items_;
};

}  // namespace xclone
