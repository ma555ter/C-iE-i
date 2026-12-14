from __future__ import annotations
import ctypes, math, os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

FANO_LINES: List[Tuple[int, int, int]] = [
    (0, 1, 3), (1, 2, 4), (2, 3, 5), (3, 4, 6), (4, 5, 0), (5, 6, 1), (6, 0, 2)
]

def build_fano_flags_graph() -> Tuple[List[Tuple[int, int]], Dict[int, List[Tuple[int, str]]]]:
    flags = [(p, l) for l, pts in enumerate(FANO_LINES) for p in pts]
    f2i = {fl: i for i, fl in enumerate(flags)}
    adj: Dict[int, List[Tuple[int, str]]] = {i: [] for i in range(21)}
    for idx, (p, l) in enumerate(flags):
        for p2 in FANO_LINES[l]:
            if p2 != p:
                adj[idx].append((f2i[(p2, l)], "ray"))
        for l2, pts in enumerate(FANO_LINES):
            if l2 != l and p in pts:
                adj[idx].append((f2i[(p, l2)], "vortex"))
        cp, cl = (p + 3) % 7, (l + 4) % 7
        tp = cp if cp in FANO_LINES[cl] else FANO_LINES[cl][0]
        adj[idx].append((f2i[(tp, cl)], "involution_!i"))
    return flags, adj

def _load_native_lib():
    so_path = os.path.join(os.path.dirname(__file__), "libciei.so")
    if not os.path.exists(so_path):
        return None
    try:
        lib = ctypes.CDLL(so_path)
        lib.ciei_horizon_reflect.argtypes = [ctypes.c_uint32]
        lib.ciei_horizon_reflect.restype = ctypes.c_uint32
        return lib
    except OSError:
        return None

@dataclass
class Piece:
    owner: int
    kind: str
    value: float

@dataclass
class FanoTower504Game:
    mode_cells: int = 504
    turn: int = 1
    ply: int = 0
    board: Dict[int, Piece] = field(default_factory=dict)
    history: List[dict] = field(default_factory=list)

    def __post_init__(self):
        self.flags, self.fano_adj = build_fano_flags_graph()
        self._lib = _load_native_lib()
        if not self.board:
            self.reset(self.mode_cells)

    def horizon_reflect(self, cell_id: int) -> int:
        if self._lib is not None and self.mode_cells == 504:
            return int(self._lib.ciei_horizon_reflect(cell_id))
        return (self.mode_cells - 1) - cell_id

    def decode_cell(self, cell_id: int) -> Tuple[int, int, int]:
        return cell_id // 168, (cell_id % 168) // 21, cell_id % 21

    def encode_cell(self, sector: int, oct_layer: int, flag_id: int) -> int:
        return sector * 168 + oct_layer * 21 + flag_id

    def reset(self, mode_cells: int = 504):
        assert mode_cells in (21, 63, 168, 504)
        self.mode_cells, self.turn, self.ply = mode_cells, 1, 0
        self.history.clear()
        self.board.clear()
        starts = [(0, Piece(1, "K", 100.0)), (1, Piece(1, "O", 9.0)), (3, Piece(1, "O", 9.0)),
                  (5, Piece(1, "F", 3.0)), (7, Piece(1, "F", 3.0)), (10, Piece(1, "F", 3.0))]
        if mode_cells >= 63:
            starts += [(21, Piece(1, "O", 9.0)), (42, Piece(1, "F", 3.0))]
        if mode_cells >= 168:
            starts += [(84, Piece(1, "O", 9.0)), (105, Piece(1, "F", 3.0))]
        if mode_cells == 504:
            starts += [(168, Piece(1, "O", 9.0)), (210, Piece(1, "F", 3.0))]
        for cid, piece in starts:
            if cid < mode_cells:
                self.board[cid] = piece
                m = self.horizon_reflect(cid)
                if m != cid:
                    self.board[m] = Piece(-1, piece.kind, piece.value)

    def get_neighbors(self, cell_id: int) -> List[Tuple[int, str]]:
        sector, oct_layer, flag_id = self.decode_cell(cell_id)
        moves = [(self.encode_cell(sector, oct_layer, nf), k)
                 for nf, k in self.fano_adj[flag_id] if self.encode_cell(sector, oct_layer, nf) < self.mode_cells]
        max_layers = self.mode_cells // 21
        if max_layers > 1:
            gl = sector * 8 + oct_layer
            for d in (-1, 1):
                nl = (gl + d) % max_layers
                nf = (20 - flag_id) if (gl + d < 0 or gl + d >= max_layers) else flag_id
                t = self.encode_cell(nl // 8, nl % 8, nf)
                if t < self.mode_cells and t != cell_id:
                    moves.append((t, "spiral_lift"))
        if self.mode_cells == 504 and self.board.get(cell_id) and self.board[cell_id].kind in ("K", "O"):
            for ds in (1, 2):
                moves.append((self.encode_cell((sector + ds) % 3, oct_layer, flag_id), "triality_jump"))
        m = self.horizon_reflect(cell_id)
        if m != cell_id:
            moves.append((m, "horizon_!i"))
        return moves

    def legal_moves(self, player: Optional[int] = None) -> List[Tuple[int, int, str]]:
        p = self.turn if player is None else player
        return [(cid, dst, mt) for cid, pc in self.board.items() if pc.owner == p
                for dst, mt in self.get_neighbors(cid) if dst not in self.board or self.board[dst].owner != p]

    def make_move(self, src: int, dst: int, mtype: str = "move") -> dict:
        piece = self.board.get(src)
        if piece is None or piece.owner != self.turn:
            raise ValueError(f"Illegal move from cell {src}")
        cap = self.board.pop(dst, None)
        del self.board[src]
        self.board[dst] = piece
        self.ply += 1
        self.turn *= -1
        rec = {"ply": self.ply, "from": src, "to": dst, "type": mtype,
               "piece": f"{'W' if piece.owner == 1 else 'B'}-{piece.kind}",
               "captured": f"{'W' if cap.owner == 1 else 'B'}-{cap.kind}" if cap else None,
               "next_turn": "White" if self.turn == 1 else "Black"}
        self.history.append(rec)
        return rec

    def evaluate(self) -> float:
        c = (self.mode_cells - 1) / 2.0
        return sum(pc.owner * (pc.value + 0.35 * (1.0 - abs(cid - c) / max(c, 1.0)))
                   for cid, pc in self.board.items())

    def choose_ai_move(self, depth: int = 2) -> Tuple[int, int, str]:
        player = self.turn
        moves = self.legal_moves(player)
        moves.sort(key=lambda m: (m[1] in self.board, m[2] == "horizon_!i"), reverse=True)
        best_move, best_val = moves[0], (-math.inf if player == 1 else math.inf)

        def alphabeta(d: int, alpha: float, beta: float, maximizing: bool) -> float:
            if d == 0:
                return self.evaluate()
            cur = self.legal_moves(1 if maximizing else -1)
            if not cur:
                return self.evaluate()
            cur.sort(key=lambda m: m[1] in self.board, reverse=True)
            v = -math.inf if maximizing else math.inf
            for s, t, _ in cur[:18]:
                ps, pd = self.board.pop(s), self.board.get(t)
                self.board[t] = ps
                val = alphabeta(d - 1, alpha, beta, not maximizing)
                self.board[s] = ps
                if pd is not None: self.board[t] = pd
                else: del self.board[t]
                if maximizing:
                    v = max(v, val); alpha = max(alpha, v)
                else:
                    v = min(v, val); beta = min(beta, v)
                if beta <= alpha:
                    break
            return v

        for s, t, mt in moves[:24]:
            ps, pd = self.board.pop(s), self.board.get(t)
            self.board[t] = ps
            val = alphabeta(depth - 1, -math.inf, math.inf, player == -1)
            self.board[s] = ps
            if pd is not None: self.board[t] = pd
            else: del self.board[t]
            if (player == 1 and val > best_val) or (player == -1 and val < best_val):
                best_val, best_move = val, (s, t, mt)
        return best_move
