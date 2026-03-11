#!/usr/bin/env python3
"""Minimal B-tree database engine (educational SQLite clone)."""
import sys, json, os
class Page:
    def __init__(self,is_leaf=True): self.is_leaf=is_leaf; self.keys=[]; self.values=[]; self.children=[]
class BTreeDB:
    def __init__(self,order=4): self.root=Page(); self.order=order
    def _find_leaf(self,node,key):
        if node.is_leaf: return node
        for i,k in enumerate(node.keys):
            if key<k: return self._find_leaf(node.children[i],key)
        return self._find_leaf(node.children[-1],key)
    def get(self,key):
        leaf=self._find_leaf(self.root,key)
        for i,k in enumerate(leaf.keys):
            if k==key: return leaf.values[i]
        return None
    def put(self,key,value):
        leaf=self._find_leaf(self.root,key)
        for i,k in enumerate(leaf.keys):
            if k==key: leaf.values[i]=value; return
        idx=0
        while idx<len(leaf.keys) and leaf.keys[idx]<key: idx+=1
        leaf.keys.insert(idx,key); leaf.values.insert(idx,value)
        if len(leaf.keys)>=self.order: self._split(leaf)
    def _split(self,node):
        mid=len(node.keys)//2
        right=Page(node.is_leaf)
        right.keys,right.values=node.keys[mid+1:],node.values[mid+1:]
        promote_key=node.keys[mid]
        node.keys,node.values=node.keys[:mid],node.values[:mid]
        if node==self.root:
            new_root=Page(False); new_root.keys=[promote_key]
            new_root.children=[node,right]; self.root=new_root
    def scan(self):
        def _scan(node):
            if node.is_leaf: return list(zip(node.keys,node.values))
            result=[]
            for i,child in enumerate(node.children):
                result+=_scan(child)
                if i<len(node.keys): result.append((node.keys[i],None))
            return result
        return _scan(self.root)
db=BTreeDB()
for k,v in [("alice",25),("bob",30),("charlie",35),("dave",28),("eve",22)]:
    db.put(k,v); print(f"PUT {k}={v}")
print(f"\nGET alice: {db.get('alice')}")
print(f"GET dave: {db.get('dave')}")
print(f"SCAN: {[(k,v) for k,v in db.scan() if v is not None]}")
