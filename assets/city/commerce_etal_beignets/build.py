import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
import build_all
build_all.build_one('commerce_etal_beignets')
