#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.modfalcon.falcon

@brief        Operations on matrices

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

from ...params import C_PARAM_N

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def computeGramSchmidt(
  inputMatrix           : list[list[float]]
) -> list[list[float]]:
  """
  Compute the Gram-Schmidt orthogonalization of a matrix (on the rows)

  @param  inputMatrix   [in]  (list[list[float]]) The input matrix

  @return The Gram-Schmidt orthogonalization of inputMatrix
  """
  result = [row.copy() for row in inputMatrix]
  sqNorms = [0 for _ in range(len(inputMatrix))]
  sqNorms[0] = sum(x * x for x in result[0])
  # The reduction of the first row is itself, so reduce the next rows
  for i in range(1, len(inputMatrix)):
    currentRow = inputMatrix[i]
    # One row is reduced by subtracting its projections on the previous rows
    for j in range(i):
      # The projection of ri on rj* is <ri, rj*> / <rj*, rj*> * rj*
      coefficient = sum(x * y for x, y in zip(currentRow, result[j])) / sqNorms[j]
      for k, e in enumerate(result[j]):
        result[i][k] -= coefficient * e
    sqNorms[i] = sum(x * x for x in result[i])
  return result

def insertAntiCirculantMatrix(
  poly                  : list[int],
  matrix                : list[list[int]],
  topLeftCornerI        : int             = 0,
  topLeftCornerJ        : int             = 0
):
  r"""
  Insert the anti-circulant matrix of a polynomial in a matrix
  The anti-circulant matrix of (f0 + f1*X + ... + f{n-1}*X^{n-1}) is:
   /  f0     f1     -      f{n-1} \
  | -f{n-1}  f0     -      f{n-2}  |
  |    |      \     \        |     |
   \ -f1      -  -f{n-1}    f0    /

  @param  poly            [in]      (list[int])       The polynomial we want to insert the matrix of
  @param  matrix          [in,out]  (list[list[int]]) The input/output matrix
  @option topLeftCornerI  [in]      (int)             The destination row of the matrix top
  @option topLeftCornerJ  [in]      (int)             The destination column of the matrix left
  """
  for k, currentCoefficient in enumerate(poly):
    for l in range(k):
      matrix[topLeftCornerI + C_PARAM_N - k + l][topLeftCornerJ + l] = -currentCoefficient
    for l in range(k, C_PARAM_N):
      matrix[topLeftCornerI - k + l][topLeftCornerJ + l] = currentCoefficient

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################