#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem

@brief        Encoding the master secret key into a byte array and conversely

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

from .mlkem.encoding import encodeIntsToBytes, decodeBytesToInts

from .params import C_PARAM_DSK, C_PARAM_K, C_PARAM_N

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def encodeMasterSecretKey(
  f                     : list[list[list[int]]],
  g                     : list[list[int]],
  bigF                  : list[list[int]],
  bigG                  : list[int]
):
  """
  Encode the master secret key into a byte array

  @param  f             [in]  (list[list[list[int]]]) The matrix of polynomials f
  @param  g             [in]  (list[list[int]])       The vector of polynomials g
  @param  bigF          [in]  (list[list[int]])       The vector of polynomials F
  @param  bigG          [in]  (list[int])             The polynomial G

  @raise  ValueError    If one of the coefficients is too large to be encoded

  @return The encoded master secret key
  """
  # List all the polynomials that must be encoded (in the right order)
  polynomialsToEncode = []
  for row in f:
    polynomialsToEncode += row
  polynomialsToEncode += g
  polynomialsToEncode.append(bigF[0])
  polynomialsToEncode.append(bigG)
  # Encode each polynomial and add the result into the master secret key
  masterSK = []
  for poly in polynomialsToEncode:
    # Shift the coefficients to avoid negative values
    poly = [(coef + (1 << (C_PARAM_DSK - 1))) for coef in poly]
    if not 0 <= min(poly) <= max(poly) <= (1 << C_PARAM_DSK):
      raise ValueError("One of the coefficients is too large to be encoded")
    masterSK += encodeIntsToBytes(C_PARAM_DSK, poly)
  return masterSK

def decodeMasterSecretKey(
  masterSK              : list[int]
) -> list[list[int]]:
  """
  Decode the master secret key into a matrix of polynomials

  @param  masterSK      [in]  (list[int]) The encoded master secret key

  @return The decoded master secret key: (f, g, F, G)
  """
  lengthOfOneEntry = C_PARAM_DSK * C_PARAM_N // 8
  startIndex = 0
  # Decode f from the master secret key (shift the coefficients back to signed values)
  f = []
  for _ in range(C_PARAM_K):
    row = []
    for _ in range(C_PARAM_K):
      poly = masterSK[startIndex: startIndex + lengthOfOneEntry]
      startIndex += lengthOfOneEntry
      poly = decodeBytesToInts(C_PARAM_DSK, poly)
      row.append([(coef - (1 << (C_PARAM_DSK - 1))) for coef in poly])
    f.append(row)
  # Decode g from the master secret key (shift the coefficients back to signed values)
  g = []
  for _ in range(C_PARAM_K):
    poly = masterSK[startIndex: startIndex + lengthOfOneEntry]
    startIndex += lengthOfOneEntry
    poly = decodeBytesToInts(C_PARAM_DSK, poly)
    g.append([(coef - (1 << (C_PARAM_DSK - 1))) for coef in poly])
  # Decode bigF[0] from the master secret key (shift the coefficients back to signed values)
  poly = masterSK[startIndex: startIndex + lengthOfOneEntry]
  startIndex += lengthOfOneEntry
  poly = decodeBytesToInts(C_PARAM_DSK, poly)
  bigF = [[(coef - (1 << (C_PARAM_DSK - 1))) for coef in poly]]
  bigF += [[0 for _ in range(C_PARAM_N)] for _ in range(C_PARAM_K - 1)]
  # Decode bigG from the master secret key (shift the coefficients back to signed values)
  poly = masterSK[startIndex: startIndex + lengthOfOneEntry]
  poly = decodeBytesToInts(C_PARAM_DSK, poly)
  bigG = [(coef - (1 << (C_PARAM_DSK - 1))) for coef in poly]
  return (f, g, bigF, bigG)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################