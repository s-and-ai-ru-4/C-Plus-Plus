#include <cassert>
#include <vector>
#include <iostream>
struct Node{uint32_t data=0; Node*next=nullptr;};
void printLinkedList(Node*start){ while(start){ std::cout<<"->"<<start->data; start=start->next;} std::cout<<std::endl;}
int main(){
    Node a{1,nullptr},b{2,nullptr},c{3,nullptr};
    a.next=&b; b.next=&c;
    // values and links
    assert(a.data==1 && a.next==&b);
    assert(b.data==2 && b.next==&c);
    assert(c.data==3 && c.next==nullptr);
    return 0;
}
