#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.modfalcon

@brief        Generation of a Module-NTRU instance

@author       Julien CAM

@date         2025/07/28
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from .falcon.matrices import insertAntiCirculantMatrix
from .falcon.ntru import solveNTRUEquation
from .falcon.polynomials import (
  applyFFT, inverseFFT,
  multiplyPolynomials
)

from ..params import C_PARAM_K, C_PARAM_N, C_PARAM_Q, C_PARAM_MAX_SQ_GS_NORM

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def buildTrapdoorFromPolynomials(
  f                     : list[list[list[int]]],
  g                     : list[list[int]],
  bigF                  : list[list[int]],
  bigG                  : list[int]
) -> list[list[int]]:
  """
  Build the MNTRU trapdoor from f, g, F and G

  @param  f             [in]  (list[list[list[int]]]) The matrix f (coefficients representation)
  @param  g             [in]  (list[list[int]])       The vector g (coefficients representation)
  @param  bigF          [in]  (list[list[int]])       The vector F (coefficients representation)
  @param  bigG          [in]  (list[int])             The polynomial G (coefficients representation)

  @return The MNTRU trapdoor, which is a matrix of integers
  """
  # The MNTRU trapdoor is:  [   g[0]     -     g[k-1]         G  ]
  #                         [ -f[0][0]   -   -f[0][k-1]    -F[0] ]
  #                         [    |                |           |  ]
  #                         [-f[k-1][0]  -  -f[k-1][k-1]  -F[k-1]]
  size    = (C_PARAM_K + 1) * C_PARAM_N
  result  = [[0 for _ in range(size)] for _ in range(size)]
  # Insert f into the trapdoor
  for i, row in enumerate(f):
    rowIndex = (i + 1) * C_PARAM_N
    for j, poly in enumerate(row):
      columnIndex = j * C_PARAM_N
      insertAntiCirculantMatrix([-coef for coef in poly], result, columnIndex, rowIndex)
  # Insert g into the trapdoor
  for j, poly in enumerate(g):
    columnIndex = j * C_PARAM_N
    insertAntiCirculantMatrix(poly.copy(), result, columnIndex, 0)
  # Insert F into the trapdoor
  columnIndex = C_PARAM_K * C_PARAM_N
  for i, poly in enumerate(bigF):
    rowIndex = (i + 1) * C_PARAM_N
    insertAntiCirculantMatrix([-coef for coef in poly], result, columnIndex, rowIndex)
  # Insert G into the trapdoor
  insertAntiCirculantMatrix(bigG.copy(), result, columnIndex, 0)
  return result

def checkGramSchmidtNorm(
  f                     : list[list[list[int]]],
  g                     : list[list[int]]
) -> bool:
  """
  Check that the Gram-Schmidt norm of the trapdoor associated to f and g is small enough

  @ref    ModFalcon, Page 9, "Implicit computation of ||M(B_{f,g})||_GS"

  @param  f             [in]  (list[list[list[int]]]) The matrix f (coefficients representation)
  @param  g             [in]  (list[list[int]])       The vector g (coefficients representation)

  @return True if the Gram-Schmidt norm is small enough, False otherwise
  """
  # bTilde will contain the orthogonalized basis
  bTilde = []
  # squareNorms[j] will be the <bTilde[j], bTilde[j]>, whose constant coefficient is ||bTilde[j]||^2
  squareNorms = []
  # Gram-Schmidt Orthogonalization
  for i in range(C_PARAM_K):
    # bTilde[i] = b[i]
    bi = [applyFFT(g[i])] + [applyFFT([-coef for coef in f[j][i]]) for j in range(C_PARAM_K)]
    bTilde.append(bi.copy())
    for j in range(i):
      # temp = <b[i], bTilde[j]> / <bTilde[j], bTilde[j]>
      temp = [(c1 / c2) for c1, c2 in zip(computeScalarProduct(bi, bTilde[j]), squareNorms[j])]
      # bTilde[i] -= <b[i], bTilde[j]> / <bTilde[j], bTilde[j]> * bTilde[j]
      for k in range(C_PARAM_K + 1):
        bTilde[i][k] = [(c1 - c2 * c3) for c1, c2, c3 in zip(bTilde[i][k], temp, bTilde[j][k])]
    squareNorms.append(computeScalarProduct(bTilde[i], bTilde[i]))
  # Compute squareNorms[k] = q^2 / product(<bTilde[i], bTilde[i]> for i in range(k))
  squareNorms.append([C_PARAM_Q**2 for _ in range(C_PARAM_N)])
  for i in range(C_PARAM_K):
    for j in range(C_PARAM_N):
      squareNorms[C_PARAM_K][j] /= squareNorms[i][j]
  # Compute the Gram-Schmidt norm
  squareNorms = [inverseFFT(squareNorms[i])[0].real for i in range(C_PARAM_K + 1)]
  return C_PARAM_MAX_SQ_GS_NORM > max(squareNorms)

def computeScalarProduct(
  polyVec1              : list[list[int]],
  polyVec2              : list[list[int]]
) -> list[int]:
  """
  Compute the scalar product of two vectors of polynomials

  @ref    ModFalcon, Section 2.2

  @param  polyVec1     [in]  (list[list[int]]) The first vector of polynomials (FFT representation)
  @param  polyVec2     [in]  (list[list[int]]) The second vector of polynomials (FFT representation)

  @return The scalar product <polyVec1, polyVec2> = sum(poly1 * poly2.adjugate())
  """
  result = [0 for _ in polyVec1[0]]
  for poly1, poly2 in zip(polyVec1, polyVec2):
    result = [(c0 + c1 * c2.conjugate()) for c0, c1, c2 in zip(result, poly1, poly2)]
  return result

def solveMNTRUEquation(
  f                     : list[list[list[int]]],
  g                     : list[list[int]]
) -> tuple[list[list[int]], list[int]]:
  """
  For f in Rq^{k*k} and g in Rq^k, find small F in Rq^k and G in Rq such that:
  det(f) * G - transpose(g) * Adj(f) * F = q [X^n + 1]

  @ref    ModFalcon, Page 9, "Completing the trapdoor basis"

  @param  f             [in]  (list[list[list[int]]]) The matrix f (coefficients representation)
  @param  g             [in]  (list[list[int]])       The vector g (coefficients representation)

  @return The coefficients representations of a short solution (F, G) to the MNTRU equation
  """
  if 2 != C_PARAM_K:
    raise NotImplementedError("The MNTRU equation solver is only implemented for k = 2")
  a, b, c, d = f[0][0], f[0][1], f[1][0], f[1][1]
  # alpha is the determinant of f
  # The determinant of a (2,2) matrix [a  b] is: a*d - b*c
  #                                   [c  d]
  alpha = [(c1 - c2) for c1, c2 in zip(multiplyPolynomials(a, d), multiplyPolynomials(b, c))]
  # beta is the first coordinate of transpose(g) * Adj(f)
  # The adjugate of a (2,2) matrix [a  b] is [ d  -b]
  #                                [c  d]    [-c   a]
  beta = [(c1 - c2) for c1, c2 in zip(multiplyPolynomials(g[0], d), multiplyPolynomials(g[1], c))]
  # If alpha*G - beta*F0 = q [X^n + 1]
  # then: det(f) * G - transpose(g) * Adj(f) * (F0, 0) = q [X^n + 1]
  bigF0, bigG = solveNTRUEquation(alpha, beta)
  return ([bigF0, [0 for _ in range(C_PARAM_N)]], bigG)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################