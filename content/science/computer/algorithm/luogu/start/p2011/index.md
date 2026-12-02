---
title: P2011-铺地毯
date: 2026-12-02
---

# 铺地毯

思路：每次读题时都不了解问题所要表达的意思和想要解决的问题啊。


参考代码如下：

### python

```python
import sys, io
_INPUT = """3
1 0 2 3
0 2 3 3
2 1 3 3
2 2
"""
sys.stdin = io.StringIO(_INPUT)

n = int(input())
carpet = []
for i in range(n):
    a, b, g, k = map(int, input().split())
    carpet.append( (a, b, g, k) )
x, y = map(int, input().split())

ans = -1
for i in range(n-1, -1, -1):
    a, b, g, k = carpet[i]
    if a <= x <= a + g and b <= y <= b + k:
        ans = i + 1
        break
print(ans)
```

### c

```c
#include <stdio.h>
#include <string.h>

struct Carpet {
    int a, b, g, k;
} c[10005];

int main() {
    char buf[] = "3\n1 0 2 3\n0 2 3 3\n2 1 3 3\n2 2\n";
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
```


### cpp

```cpp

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
```


### bash

```bash
#!/bin/bash
input="3
1 0 2 3
0 2 3 3
2 1 3 3
2 2
"

ptr=0
arr=()
while IFS= read -r line; do
    arr+=("$line")
done <<< "$input"

n=${arr[0]}
declare -a carpet
for ((i=1;i<=n;i++)); do
    carpet[i]=${arr[$i]}
done
xy=(${arr[$((n+1))]})
x=${xy[0]}
y=${xy[1]}
ans=-1
for ((i=n;i>=1;i--)); do
    line=(${carpet[$i]})
    a=${line[0]};b=${line[1]};g=${line[2]};k=${line[3]}
    if (( a <= x && x <= a+g && b <= y && y <= b+k )); then
        ans=$i
        break
    fi
done
echo $ans
```

### go

```go

package main

import (
	"bufio"
	"fmt"
	"strconv"
	"strings"
)

func main() {
	testInput := `3
1 0 2 3
0 2 3 3
2 1 3 3
2 2
`
	rd := strings.NewReader(testInput)
	sc := bufio.NewScanner(rd)
	sc.Scan()
	n, _ := strconv.Atoi(sc.Text())
	type Carpet struct{a,b,g,k int}
	carpet := make([]Carpet, n)
	for i := 0; i < n; i++ {
		sc.Scan()
		parts := strings.Fields(sc.Text())
		a,_ := strconv.Atoi(parts[0])
		b,_ := strconv.Atoi(parts[1])
		g,_ := strconv.Atoi(parts[2])
		k,_ := strconv.Atoi(parts[3])
		carpet[i] = Carpet{a,b,g,k}
	}
	sc.Scan()
	xy := strings.Fields(sc.Text())
	x,_ := strconv.Atoi(xy[0])
	y,_ := strconv.Atoi(xy[1])
	ans := -1
	for i := n-1; i >=0; i-- {
		c := carpet[i]
		if c.a <= x && x <= c.a + c.g && c.b <= y && y <= c.b + c.k {
			ans = i+1
			break
		}
	}
	fmt.Println(ans)
}
```

