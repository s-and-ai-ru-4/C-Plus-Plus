#include "cll.h"
#include <cassert>
#include <sstream>
#include <string>
using namespace std;

/** Capture a list's stable display representation for focused assertions. */
static string display_text(cll &list) {
    ostringstream captured;
    streambuf *original_buffer = cout.rdbuf(captured.rdbuf());
    list.display();
    cout.rdbuf(original_buffer);
    return captured.str();
}

/** Missing-item lookups must report false and leave the list unchanged. */
static void test_missing_item_preserves_list() {
    // Smallest valid list: one node whose next pointer returns to itself.
    cll single;
    single.insert_front(7);
    const string single_before = "CLL list: 7 -> 7\nTotal element: 1\n";
    assert(*single == 7);
    assert(display_text(single) == single_before);
    assert(!single.find_item(8) &&
           "find_item must reject an absent value from a one-node list");
    assert(single.get_size() == 1);
    assert(display_text(single) == single_before);

    // Ordinary list: independently built equivalent inputs display identically.
    cll ordinary;
    ordinary.insert_tail(4);
    ordinary.insert_tail(9);
    ordinary.insert_tail(2);
    cll equivalent;
    equivalent.insert_tail(4);
    equivalent.insert_tail(9);
    equivalent.insert_tail(2);
    const string ordinary_before =
        "CLL list: 4 -> 9 -> 2 -> 4\nTotal element: 3\n";
    assert(display_text(ordinary) == ordinary_before);
    assert(display_text(equivalent) == ordinary_before);
    assert(ordinary.find_item(4));
    assert(!ordinary.find_item(7) &&
           "find_item must reject a missing value from a multi-node list");
    assert(ordinary.get_size() == 3);
    assert(display_text(ordinary) == ordinary_before);
    cout << "CLL regression checks passed" << endl;
}

int main() {
    test_missing_item_preserves_list();

    /* Test CLL */
    cout << "----------- Test construct -----------" << endl;
    cll list1;
    list1.display();
    cout << "----------- Test insert front -----------" << endl;
    list1.insert_front(5);
    cout << "After insert 5 at front: " << endl;
    list1.display();
    cout << "After insert 10 3 7 at front: " << endl;
    list1.insert_front(10);
    list1.insert_front(3);
    list1.insert_front(7);
    list1.display();
    cout << "----------- Test insert tail -----------" << endl;
    cout << "After insert 18 19 20 at tail: " << endl;
    list1.insert_tail(18);
    list1.insert_tail(19);
    list1.insert_tail(20);
    list1.display();
    cout << "----------- Test find item -----------" << endl;
    if (list1.find_item(10))
        cout << "PASS" << endl;
    else
        cout << "FAIL" << endl;
    if (!list1.find_item(30))
        cout << "PASS" << endl;
    else
        cout << "FAIL" << endl;
    cout << "----------- Test * operator -----------" << endl;
    int value = *list1;
    cout << "Value at *list1: " << value << endl;
    cout << "----------- Test ++ operator -----------" << endl;
    list1.display();
    ++list1;
    cout << "After ++list1: " << endl;
    list1.display();

    return 0;
}
