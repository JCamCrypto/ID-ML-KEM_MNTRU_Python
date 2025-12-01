#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the operations on matrices

@author       Julien CAM

@date         2024/09/25
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint
from sage.all import QQ, Matrix, vector

from ..modfalcon.falcon.matrices import computeGramSchmidt

from ..params import C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testGramSchmidt(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the Gram-Schmidt orthogonalization of a matrix

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of correct tests and the total number of tests
  """
  nbCorrect, target = 0, 10
  for _ in range(target):
    inputMatrix = [[randint(-C_PARAM_Q, C_PARAM_Q) for _ in range(10)] for _ in range(10)]
    gramSchmidt = computeGramSchmidt(inputMatrix)
    # Check that the rows of the Gram-Schmidt are orthogonal
    isGramSchmidtCorrect = True
    for i in range(len(inputMatrix)):
      for j in range(i):
        scalarProductIJ = vector(gramSchmidt[i]) * vector(gramSchmidt[j])
        if 1 < scalarProductIJ:
          isGramSchmidtCorrect = False
          if verbose:
            print(f"Rows {i} and {j} are not orthogonal: {scalarProductIJ}")
          break
      if not isGramSchmidtCorrect:
        break
    if not isGramSchmidtCorrect:
      continue
    # Check that the Gram-Schmidt generate the same space as the input matrix
    if Matrix(QQ, inputMatrix).row_space() != Matrix(QQ, gramSchmidt).row_space():
      if verbose:
        print("The Gram-Schmidt do not generate the same space as the input matrix")
      continue
    nbCorrect += 1
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the operations on matrices

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = 0, 0
  t1, t2 = testGramSchmidt(verbose)
  nbCorrect += t1
  target += t2
  # Results
  if nbCorrect == target:
    print(f"The operations on matrices are correct ({target} tests have passed).")
  else:
    print("The operations on matrices are not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################