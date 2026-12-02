#include <stdio.h>
#include <string.h>

struct Carpet {
    int a, b, g, k;
} c[10005];

int main() {
    char buf[] = "3\n1 1 2 3\n2 2 3 3\n3 3 1 3\n2 2\n";
    char *p = buf;
    int n;
    sscanf(p, "%d", &n);
    p += strspn(p, " \t\n");
    for (int i = 0; i < n; i++) {
        sscanf(p, "%d %d %d %d", &c[i].a, &c[i].b, &c[i].g, &c[i].k);
        p += strspn(p, " \t\n");
    }
    int x, y;
    sscanf(p, "%d %d", &x, &y);

    int ans = -1;
    for (int i = n - 1; i >= 0; i--) {
        if (c[i].a <= x && x <= c[i].a + c[i].g && c[i].b <= y && y <= c[i].b + c[i].k) {
            ans = i + 1;
            break;
        }
    }
    printf("%d\n", ans);
    return 0;
}

