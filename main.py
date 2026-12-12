import os
import sys

# '#' -> '0', every other cell character ('.', 'S', 'E') -> '1'
TAB = bytes(48 if i == 35 else 49 for i in range(256))
MASKS = {}


def solve(data):
    tok = data.split()
    t = int(tok[0])
    p = 1
    out = []
    for _ in range(t):
        r = int(tok[p])
        c = int(tok[p + 1])
        p += 2
        grid = b"".join(tok[p:p + r])
        p += r
        # Bit i of `open_mask` is cell i in row-major order: reverse the
        # 0/1 string so the first cell becomes the least significant bit.
        open_mask = int(grid.translate(TAB)[::-1], 2)
        start = 1 << grid.find(b"S")
        goal = 1 << grid.find(b"E")
        key = (r, c)
        masks = MASKS.get(key)
        if masks is None:
            n = r * c
            first_col = ((1 << n) - 1) // ((1 << c) - 1)
            masks = (first_col ^ ((1 << n) - 1),
                     (first_col << (c - 1)) ^ ((1 << n) - 1))
            MASKS[key] = masks
        not_first, not_last = masks
        # Bidirectional breadth-first search over whole layers at once:
        # one big-int shift/or expands every frontier cell simultaneously.
        # unseen_* holds the open cells that side has not reached yet, so
        # the other side has reached a cell exactly when it left unseen_*.
        unseen_a = open_mask ^ start
        unseen_b = open_mask ^ goal
        front_a, front_b = start, goal
        dist_a = dist_b = 0
        ans = -1
        while front_a and front_b:
            if front_a.bit_count() <= front_b.bit_count():
                front_a = (((front_a & not_first) >> 1)
                           | ((front_a & not_last) << 1)
                           | (front_a >> c) | (front_a << c)) & unseen_a
                unseen_a ^= front_a
                dist_a += 1
                if front_a & ~unseen_b:
                    ans = dist_a + dist_b
                    break
            else:
                front_b = (((front_b & not_first) >> 1)
                           | ((front_b & not_last) << 1)
                           | (front_b >> c) | (front_b << c)) & unseen_b
                unseen_b ^= front_b
                dist_b += 1
                if front_b & ~unseen_a:
                    ans = dist_a + dist_b
                    break
        out.append(str(ans))
    return "\n".join(out) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        with open("/output/" + name.rsplit(".", 1)[0] + ".out", "w") as f:
            f.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
