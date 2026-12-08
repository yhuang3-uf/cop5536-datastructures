"""
Radix Priority Search Trees

Requires Python 3.9 or newer
"""
from __future__ import annotations

import dataclasses
import functools
import typing

class OrderedPair:
    """
    For RPSTs, the ordered pairs must be positive integers.
    """
    def __init__(self, x: int, y: int) -> None:
        self.__x: int = x
        self.__y: int = y

    @property
    def x(self) -> int:
        """x-coordinate of the ordered pair"""
        return self.__x
    @property
    def y(self) -> int:
        """y-coordinate of the ordered pair"""
        return self.__y

    def __eq__(self, other) -> bool:
        return self.x == other.x and self.y == other.y

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

    def __repr__(self) -> str:
        return f"OrderedPair({self.x}, {self.y})"


@dataclasses.dataclass(frozen=True)
class Interval:
    """
    Represents the interval `[start, end)`. `start` and `end` must be integers.

    Even though the interval only accepts integers, you can check if any
    `float` is in the interval. Example:
    ```python
    >>> import rpst
    >>> rpst_interval = rpst.Interval(0,11)
    >>> 11 in rpst_interval
    False
    >>> 10 in rpst_interval
    True
    >>> 0.5 in rpst_interval
    True
    >>> -0.125 in rpst_interval
    False
    >>> 0 in rpst_interval
    True
    >>> rpst_interval.midpoint()
    5
    >>> rpst_interval.left_half()
    Interval(start=0, end=5)
    >>> len(rpst_interval)
    11

    ```
    """
    start: int
    """The start index of this interval"""
    end: int
    """The end index of this interval"""

    def midpoint(self) -> int:
        """
        Gets the integer midpoint of the interval (rounded down)
        """
        return (self.start + self.end) // 2

    def left_half(self) -> Interval:
        """
        :return: The `Interval` representing the left half of the interval
        :raises ValueError: If the interval is too small.
        """
        return Interval(self.start, self.midpoint())

    def right_half(self) -> Interval:
        """
        :return: The `Interval` representing the right half of the interval
        """
        return Interval(self.midpoint(), self.end)

    def __contains__(self, number) -> bool:
        return self.start <= number < self.end

    def __len__(self) -> int:
        return self.end - self.start


@dataclasses.dataclass(repr=False)
class RpstNode:
    """
    A node within the RPST
    """
    pair: OrderedPair
    """The ordered pair associated with this `RpstNode`"""
    left_child: typing.Optional[RpstNode] = None
    """The left child of this `RpstNode`"""
    right_child: typing.Optional[RpstNode] = None
    """The right child of this `RpstNode`"""

    def copy_value(self) -> RpstNode:
        """
        Copies this `RpstNode`. Copies `Rpst.pair` only - the left child and
        right child are set to empty in the returned node.
        """
        return RpstNode(self.pair)

    def __repr__(self) -> str:
        return f"RpstNode(pair={repr(self.pair)})"

class Rpst:
    """
    Radix Priority Search Tree (RPST). RPSTs always start empty.
    """

    def __init__(self, x_limit: int) -> None:
        """
        :param x_limit: Also known as `k`, the maximum x-value within the RPST
        must be in the interval `[0, x_limit)`.
        """
        self.root: typing.Optional[RpstNode] = None
        """
        Root node of the RPST.
        """
        self.__x_limit: int = x_limit

    @property
    def x_limit(self) -> int:
        """
        Also known as `k`, the maximum x-value within the RPST
        must be in the interval `[0, x_limit)`.
        """
        return self.__x_limit

    def contains(self, pair: OrderedPair) -> bool:
        """
        Checks whether the given `OrderedPair` is in this RPST. You can also
        use the `in` operator.

        :param pair: The `OrderedPair` object to check for.
        :return: `True` if `pair` is in the `Rpst`, otherwise `False`.
        """
        try:
            self.search_node(pair)
            return True
        except KeyError:
            return False

    def insert(self, pair: OrderedPair, 
            subtree_root: typing.Optional[tuple[RpstNode, RpstNode, int, int]] = None) -> None:
        """
        :param pair: The ordered pair to insert into the RPST
        :param subtree_root: This parameter should not normally be specified,
        but allows for insertion into a subtree rather than at the root. This
        parameter should contain `(subtree_root_parent, subtree_root_node)`. 
        This parameter will be ignored if the tree is empty. Note that this
        node always has a parent because only the root node does not have a
        parent.
        :raises ValueError: If an `OrderedPair` with this x-value already
        exists within the RPST.
        """
        if pair.x < 0 or pair.x >= self.x_limit:
            raise ValueError(("Insertion failed - the x-value in ordered " + 
                    "pair {} is not within the allowable range of " + 
                    "[0, {})").format(
                pair, self.x_limit
            ))
        node_to_insert: RpstNode = RpstNode(pair)
        if self.root is None:
            # Create a new node at the root with the ordered pair.
            self.root = node_to_insert
            return
        current_parent: typing.Optional[RpstNode] = None
        """The parent of the node we are at within the tree"""
        current_node: RpstNode = self.root
        """The node we are at within the tree"""
        current_interval: Interval = Interval(0, self.x_limit)
        if subtree_root is not None:
            current_parent, current_node = subtree_root[:2]
            current_interval = Interval(*subtree_root[2:])
        while True:
            # We'll need to go down the tree. To choose the direction, we need
            # to use the x value.
            if pair.x == current_node.pair.x:
                raise ValueError(
                    ("Trying to insert ordered pair {}, but a " + 
                    "pair with the same x-value, {}, already exists.").format(
                        pair, current_node.pair
                    )
                )
            assert len(current_interval) > 0, \
                    "Logic error: cannot have interval of size 0"
            if pair.y <= current_node.pair.y:
                # Let's insert here.

                # Attach the parent pointer to the new node.
                if current_parent is None:
                    # We are the root node, we need to fix the root pointer.
                    self.root = node_to_insert
                else:
                    # Not the root node, we need to redirect the parent's
                    # pointer to the node to insert
                    
                    # We use the property that the x-values are unique to
                    # identify the node.
                    if current_parent.left_child is not None and \
                            current_parent.left_child.pair.x == current_node.pair.x:
                        # We are the left child of the parent.
                        current_parent.left_child = node_to_insert
                    else:
                        # We are the right child of the parent.
                        current_parent.right_child = node_to_insert

                # We also need to attach the children of the current node to
                # the newly-inserted node.
                node_to_insert.left_child = current_node.left_child
                node_to_insert.right_child = current_node.right_child

                # Now, we figure out where the displaced node needs to go.
                # Note `current_node` is the one that got kicked out, since
                # we just put `pair` (the node to be inserted) in.
                if current_node.pair.x < current_interval.midpoint():
                    # The displaced node belongs on the left.
                    left_child: typing.Optional[RpstNode] = node_to_insert.left_child
                    if left_child is None:
                        # Simple insert and we're done.
                        node_to_insert.left_child = current_node
                    else:
                        # Use our insert algorithm
                        self.insert(current_node.pair, (node_to_insert, left_child, 
                                current_interval.left_half().start, 
                                current_interval.left_half().end))
                else:
                    # The displaced node belongs on the right.
                    right_child: typing.Optional[RpstNode] = node_to_insert.right_child
                    if right_child is None:
                        # Simple insert and we're done.
                        node_to_insert.right_child = current_node
                    else:
                        # Use our insert algorithm
                        self.insert(current_node.pair, (node_to_insert, right_child, 
                                current_interval.right_half().start, 
                                current_interval.right_half().end))
                break
            elif pair.x < current_interval.midpoint():
                left_child = current_node.left_child
                if left_child is None:
                    # We can insert here!
                    current_node.left_child = node_to_insert
                    break
                else:
                    # Go left and try again
                    current_interval = current_interval.left_half()
                    current_node = left_child
                    current_parent = current_node
            else:
                right_child = current_node.right_child
                if right_child is None:
                    # We can insert here!
                    current_node.right_child = RpstNode(pair)
                    break
                else:
                    # Go right and try again
                    current_interval = current_interval.right_half()
                    current_node = right_child
                    current_parent = current_node

    def remove(self, pair: OrderedPair) -> OrderedPair:
        """
        Removes and returns the given pair from the RPST, if it exists.

        :param pair: The pair to remove from the RPST.
        :raises KeyError: If the given pair does not exist.
        """
        # Try to remove, raise KeyError if not exists
        node_to_remove_parent: typing.Optional[RpstNode]
        node_to_remove: RpstNode
        node_to_remove_parent, node_to_remove = self.search_node(pair)
        pair_to_return: OrderedPair = node_to_remove.pair
        node_to_remove_is_right_child: bool = False
        """If True, we are the right child of parent. Otherwise, we are left"""
        while True:
            if node_to_remove_parent is not None:
                if node_to_remove_parent.right_child is not None:
                    if node_to_remove_parent.right_child.pair.x == node_to_remove.pair.x:
                        node_to_remove_is_right_child = True
            node_to_remove_left_child: typing.Optional[RpstNode] = \
                    node_to_remove.left_child
            node_to_remove_right_child: typing.Optional[RpstNode] = \
                    node_to_remove.right_child
            if node_to_remove_left_child is not None and \
                    node_to_remove_right_child is not None:
                if node_to_remove_left_child.pair.y < node_to_remove_right_child.pair.y:
                    # Promote the left child
                    if node_to_remove_parent is None:
                        self.root = node_to_remove_left_child.copy_value()
                        self.root.left_child = node_to_remove_left_child
                        self.root.right_child = node_to_remove_right_child
                        node_to_remove_parent = self.root
                    elif node_to_remove_is_right_child:
                        node_to_remove_parent.right_child = node_to_remove_left_child.copy_value()
                        node_to_remove_parent.right_child.left_child = node_to_remove_left_child
                        node_to_remove_parent.right_child.right_child = node_to_remove_right_child
                        node_to_remove_parent = node_to_remove_right_child
                    else:
                        node_to_remove_parent.left_child = node_to_remove_left_child.copy_value()
                        node_to_remove_parent.left_child.left_child = node_to_remove_left_child
                        node_to_remove_parent.left_child.right_child = node_to_remove_right_child
                        node_to_remove_parent = node_to_remove_left_child
                    node_to_remove = node_to_remove_left_child
                else:
                    # Promote the right child
                    if node_to_remove_parent is None:
                        self.root = node_to_remove_right_child.copy_value()
                        self.root.left_child = node_to_remove_left_child
                        self.root.right_child = node_to_remove_right_child
                        node_to_remove_parent = self.root
                    elif node_to_remove_is_right_child:
                        node_to_remove_parent.right_child = node_to_remove_right_child.copy_value()
                        node_to_remove_parent.right_child.left_child = node_to_remove_left_child
                        node_to_remove_parent.right_child.right_child = node_to_remove_right_child
                        node_to_remove_parent = node_to_remove_right_child
                    else:
                        node_to_remove_parent.left_child = node_to_remove_right_child.copy_value()
                        node_to_remove_parent.left_child.left_child = node_to_remove_left_child
                        node_to_remove_parent.left_child.right_child = node_to_remove_right_child
                        node_to_remove_parent = node_to_remove_left_child
                    node_to_remove = node_to_remove_right_child
            elif node_to_remove_left_child is not None:
                # Only the left child is not None.
                if node_to_remove_parent is None:
                    self.root = node_to_remove_left_child
                elif node_to_remove_is_right_child:
                    node_to_remove_parent.right_child = node_to_remove_left_child
                else:
                    node_to_remove_parent.left_child = node_to_remove_left_child
                break
            elif node_to_remove_right_child is not None:
                # Only the right child is not None
                if node_to_remove_parent is None:
                    self.root = node_to_remove_right_child
                elif node_to_remove_is_right_child:
                    node_to_remove_parent.right_child = node_to_remove_right_child
                else:
                    node_to_remove_parent.left_child = node_to_remove_right_child
                break
            else:
                # Both children are None
                if node_to_remove_parent is None:
                    self.root = None
                elif node_to_remove_is_right_child:
                    node_to_remove_parent.right_child = None
                else:
                    node_to_remove_parent.left_child = None
                break

        return pair_to_return

    def search_node(self, query_pair: OrderedPair) -> \
            tuple[typing.Optional[RpstNode], RpstNode]:
        """
        Searches for the node containing the given ordered pair.

        :param query_pair: The pair to search through the tree with.
        :return: Pair of `(matching_node_parent, matching_node)`. 
        `matching_node_parent` is `None` if `RpstNode` is the root.
        :raises KeyError: If the matching node was not found in the free.
        """
        parent_node: typing.Optional[RpstNode] = None
        current_node: typing.Optional[RpstNode] = self.root
        current_interval: Interval = Interval(0, self.x_limit)
        while current_node is not None:
            if current_node.pair == query_pair:
                # We found our node!
                return (parent_node, current_node)
            if query_pair.y < current_node.pair.y:
                # Not in the tree, we are done.
                break
            if query_pair.x < current_interval.midpoint():
                # Go left
                current_interval = current_interval.left_half()
                parent_node = current_node
                current_node = current_node.left_child
            else:
                # Go right
                current_interval = current_interval.right_half()
                parent_node = current_node
                current_node = current_node.right_child

        # We fell off the tree without finding a suitable node.
        raise KeyError(query_pair)

    def traverse_str(self) -> str:
        """
        Gets a string representing the inorder traversal for this RPST.
        """
        current_row_nodes: list[typing.Optional[RpstNode]] = [self.root]
        next_row_nodes: list[typing.Optional[RpstNode]] = []
        output_str: str = ""
        while True:
            all_nodes_none: bool = True
            current_row_node: typing.Optional[RpstNode]
            for current_row_node in current_row_nodes:
                if current_row_node is None:
                    output_str += "NULL|"
                    next_row_nodes.extend((None, None))
                else:
                    all_nodes_none = False
                    output_str += str(current_row_node.pair) + '|'
                    next_row_nodes.extend((
                        current_row_node.left_child,
                        current_row_node.right_child,
                    ))
            current_row_nodes = next_row_nodes.copy()
            next_row_nodes.clear()
            output_str += "\n"
            if all_nodes_none:
                break
        return output_str

    def __contains__(self, pair) -> bool:
        return self.contains(pair)


