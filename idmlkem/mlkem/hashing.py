#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        Cryptographic hash and pseudo-random functions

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

from Crypto.Hash import SHA3_256, SHA3_512, SHAKE128, SHAKE256

from ..params import C_PARAM_N

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_LEN_OUTPUT_J = 32
C_VAL_N_OVER_4 = C_PARAM_N >> 2

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def applyPRF(
  eta                   : int,
  s                     : list[int],
  b                     : int
) -> list[int]:
  """
  The Pseudo-Random Function

  @ref    FIPS 203, Relation (4.3)

  @param  eta           [in]  (int)       A byte
  @param  s             [in]  (list[int]) An array of bytes
  @param  b             [in]  (int)       A byte

  @return An array of (C_PARAM_N * eta / 4) bytes = (2 * C_PARAM_N * eta) bits
  """
  byteGenerator = SHAKE256.new()
  byteGenerator.update(bytes(s + [b]))
  return list(byteGenerator.read(C_VAL_N_OVER_4 * eta))

def initXOF(
  s                     : list[int]
) -> SHAKE128:
  """
  Initialize the eXtendable Output Function

  @ref    FIPS 203, Relation (4.6)

  @param  s             [in]  (list[int]) An array of bytes

  @return A pseudo-random generator initialized with the given input
  """
  result = SHAKE128.new()
  result.update(bytes(s))
  return result

def generateBytesFromXOF(
  byteGenerator         : SHAKE128,
  number                : int
) -> list[int]:
  """
  Generate some bytes from the eXtendable Output Function

  @ref    FIPS 203, Relation (4.6)

  @param  byteGenerator [in]  (SHAKE128)  A pseudo-random generator
  @param  number        [in]  (int)       The number of bytes to output

  @return An array of pseudo-random bytes
  """
  return list(byteGenerator.read(number))

def applyH(
  s                     : list[int]
) -> list[int]:
  """
  The cryptographic hash function H

  @ref    FIPS 203, Relation (4.4)

  @param  s             [in]  (list[int]) An array of bytes

  @return An array of 32 bytes
  """
  byteGenerator = SHA3_256.new()
  byteGenerator.update(bytes(s))
  return list(byteGenerator.digest())

def applyJ(
  s                     : list[int]
) -> list[int]:
  """
  The cryptographic hash function J

  @ref    FIPS 203, Relation (4.4)

  @param  s             [in]  (list[int]) An array of bytes

  @return An array of C_LEN_OUTPUT_J bytes
  """
  byteGenerator = SHAKE256.new()
  byteGenerator.update(bytes(s))
  return list(byteGenerator.read(C_LEN_OUTPUT_J))

def applyG(
  c                     : list[int]
) -> tuple[list[int], list[int]]:
  """
  The cryptographic hash function G

  @ref    FIPS 203, Relation (4.5)

  @param  c             [in]  (list[int]) An array of bytes

  @return Two arrays of 32 bytes
  """
  byteGenerator = SHA3_512.new()
  byteGenerator.update(bytes(c))
  result = list(byteGenerator.digest())
  return (result[:32], result[32:])

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################