import sys
sys.path.insert(0, r'C:\Projects\Populate\book-reader')

import tempfile
from pathlib import Path
import notes
import component_placer
import relationship_store

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / 'notes'
    root.mkdir()
    
    # Create a note first
    notes.save_note(['Physics', 'Heat Capacity'], {'name': 'Heat Capacity', 'definition': 'test', 'source': 'test p.51', 'purpose': 'test', 'verified': False, 'date': '2026-12-26', 'attributes': [], 'relationships': []}, root=root)
    
    record1 = {"key": "k", "components": [{"kind": "definition", 
                                "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
                                "sentence_ids": ["aaaa00000001"]}]}
    items1 = [{"id": "aaaa00000001", "text": "Heat capacity is the heat needed to raise temperature by one kelvin.",
              "kind": "sentence", "heading": "Heat Capacity",
              "book": "Physics", "chapter": "Unit 3", "position": 0, "page": 51,
              "prev": None, "next": None}]
    
    try:
        s1 = component_placer.place([record1], items1, root=root, subject="Physics")
        print("s1:", s1)
        print("s1 type:", type(s1))
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("Exception caught!")
