#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        Generation of pseudo-random polynomials

@author       Julien CAM

@date         2024/06/20
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from .binary import convertBytesToBits
from .hashing import applyPRF, initXOF, generateBytesFromXOF

from ..params import C_PARAM_N, C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def sampleNTT(
  seed                  : list[int]
) -> list[int]:
  """
  Outputs a uniformly random element of Tq

  @ref    FIPS 203, Algorithm 7

  @param  seed          [in]  (list[int]) An array of bytes, used to generate randomness

  @return An array of integers, that are the coefficients of the generated element of Tq
  """
  byteGenerator = initXOF(seed)
  result = []
  while C_PARAM_N > len(result):
    c0, c1, c2 = generateBytesFromXOF(byteGenerator, 3)
    d1 = c0 + ((c1 & 0x0F) << 8)
    d2 = (c1 >> 4) + (c2 << 4)
    if C_PARAM_Q > d1:
      result.append(d1)
    if C_PARAM_Q > d2 and C_PARAM_N > len(result):
      result.append(d2)
  return result

def samplePolyCBD(
  eta                   : int,
  s                     : list[int],
  b                     : int
) -> list[int]:
  """
  Outputs an element of Rq sampled from CBD(eta)

  @ref    FIPS 203, Algorithm 8

  @param  eta           [in]  (int)       The parameter of the Centered Binomial Distribution
  @param  s             [in]  (list[int]) An array of bytes, used to generate randomness
  @param  b             [in]  (int)       A byte, used to generate randomness

  @return An array of integers, that are the coefficients of the generated element of Rq
  """
  result = []
  bitArray = convertBytesToBits(applyPRF(eta, s, b))
  for i in range(C_PARAM_N):
    x, y = 0, 0
    for j in range(eta):
      x += bitArray[2*i*eta + j]
      y += bitArray[2*i*eta + eta + j]
    result.append((x - y) % C_PARAM_Q)
  return result

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################