#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mldsa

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

from ..params import C_PARAM_Q, C_PARAM_N, C_PARAM_N_LOG

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_NTT_ZETA      = 1306
C_NTT_INV_N     = 8372233

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def addPolynomials(
  poly1                 : list[int],
  poly2                 : list[int]
) -> list[int]:
  """
  Compute the sum of two polynomials, either in coefficients or NTT representations

  @ref    FIPS 204, Algorithm 44

  @param  poly1         [in]  (list[int]) The first polynomial (coefficients or NTT form)
  @param  poly2         [in]  (list[int]) The second polynomial (coefficients or NTT form)

  @return The coefficients (or NTT form) of the sum of the input polynomials
  """
  return [(a + b) % C_PARAM_Q for a, b in zip(poly1, poly2)]

def subtractPolynomials(
  poly1                 : list[int],
  poly2                 : list[int]
) -> list[int]:
  """
  Compute the difference of two polynomials, either in coefficients or NTT representations

  @param  poly1         [in]  (list[int]) The first polynomial (coefficients or NTT form)
  @param  poly2         [in]  (list[int]) The second polynomial (coefficients or NTT form)

  @return The coefficients (or NTT form) of the difference of the input polynomials
  """
  return [(a - b) % C_PARAM_Q for a, b in zip(poly1, poly2)]

def reverseBitRepresentation(
  x                     : int,
  bitLength             : int = C_PARAM_N_LOG
) -> int:
  """
  Compute the integer represented by bit-reversing the input integer

  @ref    FIPS 204, Algorithm 43

  @param  x             [in]  (int)       The input integer
  @option bitLength     [in]  (int)       The number of bits to reverse

  @return The integer corresponding to bit-reversing the representation of x on bitLength bits
  """
  y = 0
  for _ in range(bitLength):
    y <<= 1
    y += (x & 1)
    x >>= 1
  return y

def applyNTT(
  poly                  : list[int]
) -> list[int]:
  """
  Compute the NTT representation of a polynomial given in coefficients representation

  @ref    FIPS 204, Algorithm 41

  @param  poly          [in]  (list[int]) The coefficients of the input polynomial

  @return The NTT representation of the input polynomial
  """
  result = poly.copy()
  i = 1
  length = C_PARAM_N // 2
  while length >= 1:
    for start in range(0, C_PARAM_N, 2*length):
      zeta = pow(C_NTT_ZETA, reverseBitRepresentation(i), C_PARAM_Q)
      i += 1
      for j in range(start, start + length):
        t = (zeta * result[j + length]) % C_PARAM_Q
        result[j + length] = (result[j] - t) % C_PARAM_Q
        result[j] = (result[j] + t) % C_PARAM_Q
    length >>= 1
  return result

def inverseNTT(
  poly                  : list[int]
) -> list[int]:
  """
  Compute the coefficient representation of a polynomial given in NTT form

  @ref    FIPS 204, Algorithm 42

  @param  poly          [in]  (list[int]) The input NTT form

  @return The coefficients representation of the input polynomial
  """
  result = poly.copy()
  i = C_PARAM_N - 1
  length = 1
  while length <= C_PARAM_N // 2:
    for start in range(0, C_PARAM_N, 2*length):
      zeta = pow(C_NTT_ZETA, reverseBitRepresentation(i), C_PARAM_Q)
      i -= 1
      for j in range(start, start + length):
        t = result[j]
        result[j] = (t + result[j + length]) % C_PARAM_Q
        result[j + length] = (zeta * (result[j + length] - t)) % C_PARAM_Q
    length <<= 1
  for i, temp in enumerate(result):
    result[i] = (temp * C_NTT_INV_N) % C_PARAM_Q
  return result

def multiplyNTTs(
  poly1            : list[int],
  poly2            : list[int]
) -> list[int]:
  """
  Computes the product of two NTT representations

  @ref    FIPS 204, Algorithm 45

  @param  poly1         [in]  (list[int]) The first polynomial
  @param  poly2         [in]  (list[int]) The second polynomial

  @return The NTT form of the product of the input polynomials
  """
  return [(a * b) % C_PARAM_Q for a, b in zip(poly1, poly2)]

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################