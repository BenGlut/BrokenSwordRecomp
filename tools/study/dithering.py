#!/usr/bin/env python3
"""dithering.py: the street, the panel and the save slots in the three dithering modes (rule C92), two pictures a mode, in logs/shots.
The game is running and stands in the first street: tools/run/kit.sh study <set up kit folder> tools/study/dithering.py"""
import os, subprocess, sys
EXPLORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'run', 'explore.py')
def steps(*s): subprocess.run([sys.executable, EXPLORE, *s], check=True)
def modes(scene): steps(*[step for m in (0, 1, 2) for step in (f'd:dithering,mode={m}', 'w2', f'x:{scene}-{m}a', 'w1', f'x:{scene}-{m}b')])
modes('street')
steps('pSELECT', 'w6'); modes('panel')
steps('O:155,241', 'H:155,241', 'w3', 'O:230,245', 'H:230,245', 'w30'); modes('slots')
