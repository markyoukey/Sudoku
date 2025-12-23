This is my solution to LeetCode's Problem #37.  https://leetcode.com/problems/sudoku-solver/

This is a numpy-based, alternating inference chain (AIC) solver. The basic logic is that an AIC is an odd number of alternating strong and weak links. 
The endpoints of an AIC have a strong link between them.  When two strongly related candidates are in the same house, we can eliminate other candidates in that house.

Definitions:

  1) Candidate:  a number that we can choose to put in a cell
  2) Strong Link/relation: a relationship between two candidate solutions where if one is FALSE, the other must be true.
  3) Weak Link/relation: a relationship between two candidate solutions where if one is TRUE, the other must be false.
  4) House: a row, column, or block that the cell influences (there can only be one instance of the digits 1-9 in each house)
  5) AIC Chain: a series of candidates that are related by strong or weak links.  An AIC chain starts and ends with strong links, and alternates between strong and weak links through the body of the chain.

Conclusions: 
  1) Each candidate in the chain must be strongly linked to at least one neighbor.  Therefore only candidates with at least one strong link will be in the chain.
  2) An AIC chain establishes a Strong Link between its endpoints (Proof below), so chains can be treated as a single strong link.
  3) Long chains can be found by repeatedly finding new strong links (3-link chain endpoints) and using those links as the first link in a new chain.

Logic "proofs":

  Strong links are bi-directional (have the commutative property).  Consider a Strong link between A and B.
    
    By definition, if A is False, B is True.  ¬A⇒B   (Not A implies B)
    if B is not True, then A cannot be False. Reworded:
    if B is   False , then A      is   True.   ¬B⇒A  (Not B implies A)
    Therefore strong links are bi-directional. Equivalently: A∨B  (A or B)
  
  Weak links are bi-directional (have the commutative property).  Consider a Weak link between A and B.
  
    By definition, if A is True, B is False.   A⇒¬B  (A implies not B)
    if B is not False, then A cannot be True.  Reworded:
    if B is   True   , then A      is   False. B⇒¬A  (B implies not A)
    Therefore weak links are bi-directional. Equivalently: ¬(A∧B)  (Not (A and B))
  
  Chains:
  
    -Must be an odd number of links, starting and ending with strong links.  
     For our purposes, this is a Strong - Weak - Strong, 3-link chain.
    
    A ==strong== B --weak-- C ==strong== D
    A ∨ B , ¬(B∧C) , C ∨ D
    If Not A: B.  If B: Not C. If not C: D.  
    Therefore: ¬A⇒D (Not A implies D)
    
    Backwards:
    D ∨ C , ¬(C∧B) , B ∨ A
    If Not D: C. If C: Not B. If not B: A.
    Therefore: ¬D⇒A (Not D implies A)
    
    Both ends cannot be False (if one end is False, it implies the other is True)
    ¬A⇒D and ¬D⇒A is equivalent to A∨D  (A or D), which is the definition of a strong link between A and D.

Strong link possibilities:
  1) Same number in same cells:  Irrelevant chain.  Do nothing.
  2) Same number in different cells (cell A and B):  Since at least one must be true, we can eliminate this candidate from cells that reside in the overlapping houses of A and B.
  3) Different number in same cell: Since at least one must be true, eliminate all other candidates from the cell.
  4) Different number in different cells: If the cells are in the same house, eliminate each other's candidate from each other's cell (eliminate A's candidate from Cell B, and B's candidate
       from Cell A).  If they are in different houses, it'd an irrelevant chain; do nothing.

Thanks to John Musgrave for his explanation of AIC chains at http://manifestmaster.com/Sudoku_Articles/chains/AIC.html
