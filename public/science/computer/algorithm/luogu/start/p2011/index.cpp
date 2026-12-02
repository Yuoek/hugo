
#include <iostream>
#include <sstream>
#include <string>
using namespace std;

struct Carpet {
    int a, b, g, k;
} c[10005];

#define USE_TEST_DATA 1

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, x, y;
    if (USE_TEST_DATA) {
        stringstream ss("3\n1 0 2 3\n0 2 3 3\n2 1 3 3\n2 2\n");
        ss >> n;
        for (int i = 0; i < n; i++) {
            ss >> c[i].a >> c[i].b >> c[i].g >> c[i].k;
        }
        ss >> x >> y;
    } else {
        cin >> n;
        for (int i = 0; i < n; i++) {
            cin >> c[i].a >> c[i].b >> c[i].g >> c[i].k;
        }
        cin >> x >> y;
    }
    int ans = -1;
    for (int i = n - 1; i >= 0; i--) {
        if (c[i].a <= x && x <= c[i].a + c[i].g && c[i].b <= y && y <= c[i].b + c[i].k) {
            ans = i + 1;
            break;
        }
    }
    cout << ans << '\n';
    return 0;
}
