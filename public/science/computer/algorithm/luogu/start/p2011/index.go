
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
