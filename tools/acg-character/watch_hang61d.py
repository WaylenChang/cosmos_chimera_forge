"""Run the Roen-only regression check."""
import runpy,sys
sys.argv[1:]=['hang61d']
runpy.run_module('watch_hang61',run_name='__main__')
