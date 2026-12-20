// 2 層の格子の上で A* 探索をする（配線用）。Python から ctypes で呼ぶ
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t f; int32_t idx; } node_t;
static node_t *heap; static int hsize, hcap;
static void hpush(int32_t f, int32_t idx) {
  if (hsize >= hcap) { hcap = hcap ? hcap * 2 : 1 << 16; heap = realloc(heap, sizeof(node_t) * hcap); }
  int i = hsize++;
  while (i > 0) { int p = (i - 1) / 2; if (heap[p].f <= f) break; heap[i] = heap[p]; i = p; }
  heap[i].f = f; heap[i].idx = idx;
}
static node_t hpop(void) {
  node_t top = heap[0]; node_t last = heap[--hsize]; int i = 0;
  for (;;) { int l = 2 * i + 1, r = l + 1, m = i; int32_t fm = last.f;
    if (l < hsize && heap[l].f < fm) { m = l; fm = heap[l].f; }
    if (r < hsize && heap[r].f < fm) { m = r; }
    if (m == i) break; heap[i] = heap[m]; i = m; }
  heap[i] = last; return top;
}
static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1};
static const int DY[8] = {0, 0, 1, -1, 1, -1, 1, -1};
static const int DC[8] = {10, 10, 10, 10, 14, 14, 14, 14};

// own: [2][H][W] 配線の太さの区分の占有（0=空き, net=自分, それ以外=だめ）
// vown: [2][H][W] ビアの占有
// start/target: [2][H][W] uint8
// 戻り値: 経路の点の数（out に layer*W*H + y*W + x、終点から始点の順）。見つからないと -1
int astar(int W, int H, const int32_t *own, const int32_t *vown, int32_t net,
          const uint8_t *start, const uint8_t *target, int costB10, int viacost,
          const int32_t *tx, const int32_t *ty, int nt, int32_t *out, int maxout, int maxexp) {
  int N = W * H; int NN = 2 * N;
  int32_t *g = malloc(sizeof(int32_t) * NN); int32_t *par = malloc(sizeof(int32_t) * NN);
  uint8_t *closed = calloc(NN, 1); int8_t *dir = malloc(NN);
  for (int i = 0; i < NN; i++) { g[i] = 0x3fffffff; par[i] = -1; dir[i] = -1; }
  hsize = 0;
  #define FREE(i) (own[i] == 0 || own[i] == net)
  #define VFREE(c) ((vown[c] == 0 || vown[c] == net) && (vown[(c) + N] == 0 || vown[(c) + N] == net))
  #define HEUR(c) ({ int _x = (c) % W, _y = (c) / W, _b = 0x3fffffff; for (int _k = 0; _k < nt; _k++) { int ax = abs(_x - tx[_k]), ay = abs(_y - ty[_k]); int d = (ax > ay) ? (10 * (ax - ay) + 14 * ay) : (10 * (ay - ax) + 14 * ax); if (d < _b) _b = d; } _b; })
  for (int i = 0; i < NN; i++) if (start[i] && FREE(i)) { g[i] = 0; hpush(HEUR(i % N), i); }
  int found = -1, expanded = 0;
  while (hsize > 0) {
    node_t nd = hpop(); int u = nd.idx;
    if (closed[u]) continue; closed[u] = 1;
    if (target[u]) { found = u; break; }
    if (++expanded > maxexp) break;
    int L = u / N, c = u % N, x = c % W, y = c / W;
    int mul = L ? costB10 : 10;
    for (int k = 0; k < 8; k++) {
      int nx = x + DX[k], ny = y + DY[k];
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      int v = L * N + ny * W + nx;
      if (closed[v] || !FREE(v)) continue;
      if (k >= 4) { // 斜めのとき、角を削らない
        int a = L * N + y * W + nx, b = L * N + ny * W + x;
        if (!FREE(a) || !FREE(b)) continue;
      }
      int cost = DC[k] * mul / 10;
      if (dir[u] >= 0 && dir[u] != k) cost += 6;
      int ng = g[u] + cost;
      if (ng < g[v]) { g[v] = ng; par[v] = u; dir[v] = k; hpush(ng + HEUR(ny * W + nx), v); }
    }
    // ビアで反対の層へ
    if (VFREE(c)) {
      int v = (1 - L) * N + c;
      if (!closed[v] && FREE(v)) {
        int ng = g[u] + viacost;
        if (ng < g[v]) { g[v] = ng; par[v] = u; dir[v] = -1; hpush(ng + HEUR(c), v); }
      }
    }
  }
  int n = -1;
  if (found >= 0) { n = 0; int u = found; while (u >= 0 && n < maxout) { out[n++] = u; u = par[u]; } }
  free(g); free(par); free(closed); free(dir);
  return n;
}
