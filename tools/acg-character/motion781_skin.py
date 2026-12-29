"""Independent narrow-phase checks on all 133 fitting poses and weapon faces."""

from unittest.mock import patch
import motion742_check as sk
from motion781_body import K, OUT, prop, setup


def main():
    _, _, _, controls = setup()
    with (
        patch.multiple(sk, OUT=OUT, prop=prop),
        patch.multiple(sk.body, KEY={K: controls}, EVENT={K: 17}, CLIPS=(K,)),
    ):
        sk.run((K,))


if __name__ == "__main__":
    main()
