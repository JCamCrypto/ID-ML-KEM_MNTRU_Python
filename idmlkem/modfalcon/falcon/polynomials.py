#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.modfalcon.falcon

@brief        Operations on polynomials

@author       Julien CAM

@date         2024/06/21
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from math import cos, sin, pi

from ...mldsa.polynomials import reverseBitRepresentation

from ...params import C_PARAM_Q, C_PARAM_N, C_PARAM_N_LOG

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_LEN_EXPONENT  = C_PARAM_N_LOG

C_FFT_PRECISION = 10

C_NTT_ZETA      = 1306
C_NTT_INV_N     = 8372233

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def multiplyPolynomials(
  inputPoly1            : list[int],
  inputPoly2            : list[int],
  n                     : int     = C_PARAM_N
) -> list[int]:
  """
  Multiply two polynomials in Z[X]/(X^n + 1) in coefficients representation

  @param  inputPoly1    [in]  (list[int]) The first polynomial (coefficients representation)
  @param  inputPoly2    [in]  (list[int]) The second polynomial (coefficients representation)
  @param  n             [in]  (int)       The degree of the modulus polynomial

  @return The coefficients representation of the product in Z[X]/(X^n + 1)
  """
  result = [0 for _ in range(n)]
  for i in range(n):
    for j in range(n):
      if (i + j) < n:
        result[i + j] += inputPoly1[i] * inputPoly2[j]
      else:
        result[i + j - n] -= inputPoly1[i] * inputPoly2[j]
  return result

def applyFFT(
  poly                  : list[int],
  n                     : int     = C_PARAM_N
) -> list[int]:
  """
  Compute the FFT representation of a polynomial given in coefficients representation

  @param  poly          [in]  (list[int]) The coefficients of the input polynomial
  @option n             [in]  (int)       The degree of the modulus polynomial X^n + 1

  @return The FFT representation of the input polynomial
  """
  zeta = cos(pi / n) + 1j * sin(pi / n)
  result = poly.copy()
  i = 1
  length = n // 2
  while length >= 1:
    for start in range(0, n, 2*length):
      omega = zeta ** reverseBitRepresentation(i, n.bit_length() - 1)
      i += 1
      for j in range(start, start + length):
        t = omega * result[j + length]
        result[j + length] = result[j] - t
        result[j] = result[j] + t
    length >>= 1
  for i, c in enumerate(result):
    result[i] = round(c.real, C_FFT_PRECISION) + 1j * round(c.imag, C_FFT_PRECISION)
  return result

def inverseFFT(
  poly                  : list[int],
  n                     : int     = C_PARAM_N
) -> list[int]:
  """
  Compute the coefficient representation of a polynomial given in FFT form

  @param  poly          [in]  (list[int]) The input FFT form
  @option n             [in]  (int)       The degree of the modulus polynomial X^n + 1

  @return The coefficients representation of the input polynomial
  """
  zeta = cos(pi / n) + 1j * sin(pi / n)
  result = poly.copy()
  i = n - 1
  length = 1
  while length <= n // 2:
    for start in range(0, n, 2*length):
      omega = zeta ** reverseBitRepresentation(i, n.bit_length() - 1)
      i -= 1
      for j in range(start, start + length):
        t = result[j]
        result[j] = t + result[j + length]
        result[j + length] = omega * (result[j + length] - t)
    length <<= 1
  for i, c in enumerate(result):
    c /= n
    result[i] = round(c.real, C_FFT_PRECISION) + 1j * round(c.imag, C_FFT_PRECISION)
  return result

def multiplyFFTs(
  poly1                 : list[int],
  poly2                 : list[int]
) -> list[int]:
  """
  Computes the product of two FFT representations

  @param  poly1         [in]  (list[int]) The first polynomial
  @param  poly2         [in]  (list[int]) The second polynomial

  @return The FFT form of the product of the input polynomials
  """
  return [a * b for a, b in zip(poly1, poly2)]

def computeInverseOfNTT(
  poly                  : list[int]
) -> list[int] | None:
  """
  Compute the inverse of a polynomial modulo phi and modulo q, if it exists

  @param  poly          [in]  (list[int]) The polynomial that we want to inverse (in NTT form)

  @raise  ValueError              If the input polynomial is not invertible

  @return The inverse of the input polynomial, if it exists
  """
  # The input polynomial is invertible if and only if its NTT contains no 0
  if any(0 == c for c in poly):
    raise ValueError("The input polynomial is not invertible in Rq = Zq[x]/(X^n+1)")
  # If it is invertible, the inverse of the NTT form can be computed component-wise
  # We use Fermat's Little Theorem: x * x^{q-2} = x^{q-1} = 1 mod q
  return [pow(c, C_PARAM_Q - 2, C_PARAM_Q) for c in poly]

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################