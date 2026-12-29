"""Replay every finite part of the I50 construction. Run without -O."""
if not __debug__:
    raise RuntimeError("Run with assertions enabled, without -O")

import check_paths
import check_layers
import check_caps

if __name__ == '__main__':
    check_paths.check()
    check_layers.check()
    check_caps.main()
    print("I50: finite checks passed.")
