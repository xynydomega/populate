import sys
sys.path.insert(0, r'C:\Projects\Populate\book-reader')

import relationship_store

record1 = {"key": "k", "components": [{"kind": "definition", 
                                "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
                                "sentence_ids": ["aaaa00000001"]}]}
items1 = [{"id": "aaaa00000001", "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
          "kind": "sentence", "heading": "Heat Capacity",
          "book": "Physics", "chapter": "Unit 3", "position": 0, "page": 51,
          "prev": None, "next": None}]

by_id = {i['id']: i for i in items1}
merged = relationship_store._merge([record1], by_id)
print("merged:", merged)
