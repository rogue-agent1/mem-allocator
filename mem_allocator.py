#!/usr/bin/env python3
"""mem_allocator - Memory allocator simulation."""
import argparse, json

class FirstFit:
    def __init__(self, size):
        self.size = size; self.free = [(0, size)]; self.allocs = {}; self.next_id = 0

    def malloc(self, size):
        for i, (start, length) in enumerate(self.free):
            if length >= size:
                self.next_id += 1
                self.allocs[self.next_id] = (start, size)
                if length == size: self.free.pop(i)
                else: self.free[i] = (start + size, length - size)
                return self.next_id
        return None

    def free_block(self, block_id):
        if block_id not in self.allocs: return False
        start, size = self.allocs.pop(block_id)
        self.free.append((start, size))
        self.free.sort()
        self._coalesce()
        return True

    def _coalesce(self):
        merged = []
        for start, size in self.free:
            if merged and merged[-1][0] + merged[-1][1] == start:
                merged[-1] = (merged[-1][0], merged[-1][1] + size)
            else:
                merged.append((start, size))
        self.free = merged

    def stats(self):
        total_free = sum(s for _, s in self.free)
        return {"total": self.size, "allocated": self.size - total_free,
                "free": total_free, "fragments": len(self.free), "blocks": len(self.allocs)}

class BuddyAllocator:
    def __init__(self, size):
        self.size = size; self.order = size.bit_length() - 1
        self.free = {i: [] for i in range(self.order + 1)}
        self.free[self.order] = [0]; self.allocs = {}

    def malloc(self, size):
        order = max(0, (size - 1).bit_length())
        for o in range(order, self.order + 1):
            if self.free[o]:
                addr = self.free[o].pop(0)
                while o > order:
                    o -= 1; buddy = addr + (1 << o)
                    self.free[o].append(buddy)
                self.allocs[addr] = order
                return addr
        return None

    def free_block(self, addr):
        if addr not in self.allocs: return False
        order = self.allocs.pop(addr)
        while order < self.order:
            buddy = addr ^ (1 << order)
            if buddy in self.free[order]:
                self.free[order].remove(buddy)
                addr = min(addr, buddy); order += 1
            else: break
        self.free[order].append(addr)
        return True

def main():
    p = argparse.ArgumentParser(description="Memory allocator simulation")
    p.add_argument("-s", "--size", type=int, default=1024)
    p.add_argument("-a", "--algorithm", choices=["first-fit", "buddy"], default="first-fit")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    alloc = BuddyAllocator(args.size) if args.algorithm == "buddy" else FirstFit(args.size)
    if args.demo:
        ids = []
        for s in [64, 128, 32, 256, 64]:
            r = alloc.malloc(s)
            print(f"malloc({s}) -> {r}")
            if r is not None: ids.append(r)
        if isinstance(alloc, FirstFit): print(json.dumps(alloc.stats(), indent=2))
        for i in ids[:2]:
            alloc.free_block(i)
            print(f"free({i})")
        r = alloc.malloc(100)
        print(f"malloc(100) -> {r}")
        if isinstance(alloc, FirstFit): print(json.dumps(alloc.stats(), indent=2))

if __name__ == "__main__":
    main()
