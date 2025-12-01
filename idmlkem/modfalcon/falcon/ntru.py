#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.modfalcon.falcon

@brief        Generation of an NTRU instance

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

from .polynomials import applyFFT, inverseFFT, multiplyPolynomials

from ...params import C_PARAM_N, C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def computeBestApproximationFactor(
  f                     : list[complex],
  g                     : list[complex],
  bigF                  : list[complex],
  bigG                  : list[complex],
  n                     : int
) -> list[int]:
  """
  Compute k in Z[X]/(X^n + 1) such that (F, G) - k * (f, g) is as small as possible

  @ref    Falcon v1.2, Algorithm 7, Line 2

  @param  f             [in]  (list[complex]) The polynomial f (FFT representation)
  @param  g             [in]  (list[complex]) The polynomial g (FFT representation)
  @param  bigF          [in]  (list[complex]) The polynomial F (FFT representation)
  @param  bigG          [in]  (list[complex]) The polynomial G (FFT representation)
  @param  n             [in]  (int)           The degree of the modulus polynomial

  @return The coefficient representation of k
  """
  result = []
  for cF, cG, cBigF, cBigG in zip(f, g, bigF, bigG):
    cFBar = cF.conjugate()
    cGBar = cG.conjugate()
    result.append((cBigF * cFBar + cBigG * cGBar) / (cF * cFBar + cG * cGBar))
  return [int(round(c.real)) for c in inverseFFT(result, n)]

def computeFieldNorm(
  inputPoly             : list[int],
  n                     : int
) -> list[int]:
  """
  For power-of-two n, project an element of Q[X]/(X^n + 1) onto Q[X]/(X^{n/2} + 1)

  @ref    Falcon v1.2, Relation (3.25)

  @param  inputPoly     [in]  (list[int]) The input polynomial (coefficients representation)
  @param  n             [in]  (int)       The degree of the input modulus polynomial

  @return The coefficients representation of the projection in Q[X]/(X^{n/2} + 1)
  """
  temp = n >> 1
  # (f0, f1) = split(f)
  f0 = [inputPoly[2*i] for i in range(temp)]
  f1 = [inputPoly[2*i + 1] for i in range(temp)]
  # (f0, f1) = (f0^2, f1^2)
  f0 = multiplyPolynomials(f0, f0, temp)
  f1 = multiplyPolynomials(f1, f1, temp)
  # f0^2 -= X * f1^2
  temp -= 1
  f0[0] += f1[temp]
  for i in range(temp):
    f0[i + 1] -= f1[i]
  return f0

def reduce(
  f                     : list[int],
  g                     : list[int],
  bigF                  : list[int],
  bigG                  : list[int],
  n                     : int
):
  """
  Reduce (F, G) by subtracting a integral multiple of (f, g)

  @ref    Falcon v1.2, Algorithm 7

  @param  f             [in]  (list[int]) The polynomial f (coefficients representation)
  @param  g             [in]  (list[int]) The polynomial g (coefficients representation)
  @param  bigF          [in]  (list[int]) The polynomial F (coefficients representation)
  @param  bigG          [in]  (list[int]) The polynomial G (coefficients representation)
  @param  n             [in]  (int)       The degree of the modulus polynomial
  """
  # All coefficients of f and g must fit in 53 bits (the precision of a 64-bit float) to apply FFT
  # If it is not the case, truncate the low-order bits
  rightShiftsForFG = max(
    53,
    min(f).bit_length(), max(f).bit_length(),
    min(g).bit_length(), max(g).bit_length()
  ) - 53
  ff = applyFFT([c >> rightShiftsForFG for c in f], n)
  gg = applyFFT([c >> rightShiftsForFG for c in g], n)

  # Because we work in finite precision to reduce very large polynomials,
  # we may need to perform the reduction several times.
  while True:
    # All coefficients of F and G must fit in 53 bits to apply FFT
    # If it is not the case, truncate the low-order bits
    rightShiftsForBigFG = max(
      53,
      min(bigF).bit_length(), max(bigF).bit_length(),
      min(bigG).bit_length(), max(bigG).bit_length()
    ) - 53
    bigFF = applyFFT([c >> rightShiftsForBigFG for c in bigF], n)
    bigGG = applyFFT([c >> rightShiftsForBigFG for c in bigG], n)

    k = computeBestApproximationFactor(ff, gg, bigFF, bigGG, n)
    if all((0 == c) for c in k):
      break

    for i, c in enumerate(multiplyPolynomials(k, f, n)):
      bigF[i] -= c << (rightShiftsForBigFG - rightShiftsForFG)
    for i, c in enumerate(multiplyPolynomials(k, g, n)):
      bigG[i] -= c << (rightShiftsForBigFG - rightShiftsForFG)

def solveNTRUEquation(
  f                     : list[int],
  g                     : list[int],
  n                     : int     = C_PARAM_N
) -> tuple[list[int], list[int]]:
  """
  For two polynomials f and g, find small F and G such that: f * G - g * F = q [X^n + 1]

  @ref    Falcon v1.2, Algorithm 6

  @param  f             [in]  (list[int]) The polynomial f (coefficients representation)
  @param  g             [in]  (list[int]) The polynomial g (coefficients representation)
  @param  n             [in]  (int)       The degree of the modulus polynomial

  @return The coefficients representations of a short solution (F, G) to the NTRU equation
  """
  if 1 == n:
    # Extended Euclidean algorithm
    r0, r1 = f[0], g[0]
    u0, u1 = 1, 0
    v0, v1 = 0, 1
    while 0 != r1:
      q = r0 // r1
      r0, r1 = r1, r0 - q * r1
      u0, u1 = u1, u0 - q * u1
      v0, v1 = v1, v0 - q * v1
    if 1 != r0:
      raise ValueError("The NTRU equation cannot be solved")
    return [-C_PARAM_Q * v0], [C_PARAM_Q * u0]
  bigF, bigG = solveNTRUEquation(computeFieldNorm(f, n), computeFieldNorm(g, n), n >> 1)
  # F(x) = F'(x^2) * g(-x)
  bigF = multiplyPolynomials([bigF[i >> 1] if (0 == (i % 2)) else 0 for i in range(n)],
                              [(-1)**i * c for i, c in enumerate(g)],
                              n)
  # G(x) = G'(x^2) * f(-x)
  bigG = multiplyPolynomials([bigG[i >> 1] if (0 == (i % 2)) else 0 for i in range(n)],
                              [(-1)**i * c for i, c in enumerate(f)],
                              n)
  reduce(f, g, bigF, bigG, n)
  return (bigF, bigG)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################