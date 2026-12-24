"""深潜者 mon_deep"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fish import *
if __name__ == '__main__': run('mon_deep', lambda: Fish(seed=7, amp=1.35, leg=1.12, arm=1.08, muscle=1.1, chest=1.05), 'deep')
