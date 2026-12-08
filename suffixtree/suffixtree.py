"""
Implementation of suffix trees.

Requires Python version 3.9 or newer
"""

import dataclasses
import typing

@dataclasses.dataclass
class SuffixTreeNode:
    """
    Represents an internal node in the suffix tree.

    External nodes, rather than a separate objects, are simply `int`s 
    representing the index within the tree that the suffix starts at.
    """
    char_index: int
    """
    The character index of this suffix tree. Note this is 1-indexed 
    rather than 0-indexed by convention, so the root is always index 1.
    """
    children: dict[str, typing.Optional[typing.Union[int, SuffixTreeNode]]]
    """
    The children of this `SuffixTreeNode`
    """


class SuffixTree:
    """
    A suffix tree is built from a string. A suffix tree is static once
    built - it can be queried but never modified.
    """

    def __init__(self, input_string: str) -> None:
        """
        :param input_string: The input string. The string should be terminated
        with the EOT character (0x04).
        """
        alphabet: set[str] = set(input_string)
        """The set of characters that appears in `input_string`"""

        self.__input_string: str = input_string

        self.root: SuffixTreeNode = SuffixTreeNode(1, dict(zip(alphabet, (None * len(alphabet)))))
        """
        The root node of the tree
        """

        # Now we construct the suffix tree.
        suffix_start_idx: int
        """The index at which the suffix starts"""
        for suffix_start_idx in reversed(range(len(input_string))):
            input_suffix: str = input_string[suffix_start_idx:]
            current_node: SuffixTreeNode = self.root
            suffix_char_idx: int
            """The index within the current suffix we are currently at"""
            for suffix_char_idx in range(len(input_suffix)):
                curr_char_in_suffix: str = input_suffix[suffix_char_idx]
                """The character we are currently on within the suffix"""
                if current_node[current_char_in_suffix] is None:
                    current_node[current_char_in_suffix] = suffix_start_idx
                else:
                    # TODO There is already a node here. We need to split this
                    # node appropriately
                    pass

    @property
    def input_string(self) -> str:
        """
        The string used to construct this suffix tree
        """
        return self.__input_string
