import sys
import heapq
class Node:
    def __init__(self,byte=None,frequency=0,left=None,right=None):
        self.byte=byte
        self.frequency=frequency
        self.left=left
        self.right=right
        self.min_byte=byte if byte is not None else min(left.min_byte,right.min_byte)
    def build_tree(frequencies):
        heap = []
        serial = 0
        for byte in range(256):
            if frequencies[byte] > 0:
                node = Node(byte, frequencies[byte])
                heapq.heappush(heap, (node.frequency, node.min_byte, serial, node))
                serial += 1
        if not heap:
            return None
        while len(heap) > 1:
            first = heapq.heappop(heap)[3]
            second = heapq.heappop(heap)[3]
            parent = Node(
                frequency=first.frequency + second.frequency,
                left=first,
                right=second)
            heapq.heappush(heap,(parent.frequency, parent.min_byte, serial, parent))
            serial += 1
        return heap[0][3]
