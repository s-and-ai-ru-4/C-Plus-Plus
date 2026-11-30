#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <sstream>

struct node {
    int val;
    node *prev;
    node *next;
};

/**
 * @brief Doubly linked list with instance-owned head pointer and injectable
 * output stream for deterministic testing.
 */
class double_linked_list {
 private:
    node *start;

 public:
    double_linked_list() : start(nullptr) {}
    ~double_linked_list() {
        node *curr = start;
        while (curr != nullptr) {
            node *next = curr->next;
            delete curr;
            curr = next;
        }
    }
    node *head() const { return start; }
    void insert(int x);
    void remove(int x);
    void search(int x, std::ostream &out = std::cout);
    void show(std::ostream &out = std::cout);
    void reverseShow(std::ostream &out = std::cout);
};

void double_linked_list::insert(int x) {
    node *t = start;
    if (start != NULL) {
        while (t->next != NULL) {
            t = t->next;
        }
        node *n = new node;
        t->next = n;
        n->prev = t;
        n->val = x;
        n->next = NULL;
    } else {
        node *n = new node;
        n->val = x;
        n->prev = NULL;
        n->next = NULL;
        start = n;
    }
}

void double_linked_list::remove(int x) {
    node *t = start;
    while (t != NULL && t->val != x) {
        t = t->next;
    }
    if (t == NULL) {
        return;
    }
    if (t->prev == NULL) {
        if (t->next == NULL) {
            start = NULL;
        } else {
            start = t->next;
            start->prev = NULL;
        }
    } else if (t->next == NULL) {
        t->prev->next = NULL;
    } else {
        t->prev->next = t->next;
        t->next->prev = t->prev;
    }
    delete t;
}

void double_linked_list::search(int x, std::ostream &out) {
    node *t = start;
    int found = 0;
    while (t != NULL) {
        if (t->val == x) {
            out << "\nFound";
            found = 1;
            break;
        }
        t = t->next;
    }
    if (found == 0) {
        out << "\nNot Found";
    }
}

void double_linked_list::show(std::ostream &out) {
    node *t = start;
    while (t != NULL) {
        out << t->val << "\t";
        t = t->next;
    }
}

void double_linked_list::reverseShow(std::ostream &out) {
    node *t = start;
    while (t != NULL && t->next != NULL) {
        t = t->next;
    }
    while (t != NULL) {
        out << t->val << "\t";
        t = t->prev;
    }
}

/**
 * @brief Verify three-node A->B->C fixture checking values and links separately.
 */
static void verify_three_node_fixture(double_linked_list &list) {
    list.insert(10);
    list.insert(20);
    list.insert(30);

    const node *a = list.head();
    assert(a != nullptr);
    const node *b = a->next;
    assert(b != nullptr && b != a);
    const node *c = b->next;
    assert(c != nullptr && c != a && c != b);

    // Check values separately from node links
    assert(a->val == 10);
    assert(b->val == 20);
    assert(c->val == 30);

    // Check forward and backward links separately
    assert(a->prev == nullptr);
    assert(b->prev == a);
    assert(c->prev == b);
    assert(c->next == nullptr);

    std::ostringstream fwd;
    list.show(fwd);
    assert(fwd.str() == "10\t20\t30\t");

    std::ostringstream rev;
    list.reverseShow(rev);
    assert(rev.str() == "30\t20\t10\t");

    std::ostringstream found;
    list.search(20, found);
    assert(found.str() == "\nFound");
}

/**
 * @brief Deterministic repeatability and isolation tests for double_linked_list.
 */
static void tests() {
    int total_tests = 0;

    // 1. Smallest supported list (1 node)
    {
        double_linked_list single;
        single.insert(1);
        const node *only = single.head();
        assert(only != nullptr);
        assert(only->val == 1);
        assert(only->prev == nullptr);
        assert(only->next == nullptr);
        ++total_tests;
    }

    // 2. Run A->B->C fixture twice in fresh isolated instances
    {
        double_linked_list run1;
        verify_three_node_fixture(run1);
        ++total_tests;

        double_linked_list run2;
        verify_three_node_fixture(run2);
        ++total_tests;
    }

    // 3. Run A->B->C fixture after another valid input sequence
    {
        double_linked_list prior;
        prior.insert(99);
        prior.insert(88);
        prior.insert(77);
        prior.remove(88);
        assert(prior.head() != nullptr && prior.head()->val == 99);
        assert(prior.head()->next != nullptr && prior.head()->next->val == 77);
        assert(prior.head()->next->prev == prior.head());

        double_linked_list after;
        verify_three_node_fixture(after);
        ++total_tests;
    }

    std::cout << "All " << total_tests << " doubly_linked_list tests passed\n";
}

int main() {
    tests();

    int choice = 0, x = 0;
    double_linked_list ob;
    do {
        std::cout << "\n1. Insert";
        std::cout << "\n2. Delete";
        std::cout << "\n3. Search";
        std::cout << "\n4. Forward print";
        std::cout << "\n5. Reverse print";
        std::cout << "\n\nEnter you choice : ";
        if (!(std::cin >> choice)) {
            break;
        }
        switch (choice) {
        case 1:
            std::cout << "\nEnter the element to be inserted : ";
            std::cin >> x;
            ob.insert(x);
            break;
        case 2:
            std::cout << "\nEnter the element to be removed : ";
            std::cin >> x;
            ob.remove(x);
            break;
        case 3:
            std::cout << "\nEnter the element to be searched : ";
            std::cin >> x;
            ob.search(x);
            break;
        case 4:
            ob.show();
            break;
        case 5:
            ob.reverseShow();
            break;
        }
    } while (choice != 0);
    return 0;
}
