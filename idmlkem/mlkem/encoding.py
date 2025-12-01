#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        Encoding arrays of integers into a byte array and conversely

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

from .binary import convertBitsToBytes, convertBytesToBits

from ..params import C_PARAM_Q

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def encodeIntsToBytes(
  d                     : int,
  intArray              : list[int]
) -> list[int]:
  """
  Encode an array of fixed-size integers into a byte array

  @ref    FIPS 203, Algorithm 5

  @param  d             [in]  (int)       The number of bits used to represent each integer
  @param  intArray      [in]  (list[int]) The fixed-size integers to encode

  @return An array of bytes
  """
  bitArray = []
  for currentInt in intArray:
    for _ in range(d):
      bitArray.append(currentInt % 2)
      currentInt >>= 1
  return convertBitsToBytes(bitArray)

def decodeBytesToInts(
  d                     : int,
  byteArray             : list[int]
) -> list[int]:
  """
  Decode a byte array into an array of fixed-size integers

  @ref    FIPS 203, Algorithm 6

  @param  d             [in]  (int)       The number of bits to use to represent each integer
  @param  byteArray     [in]  (list[int]) The byte array to decode

  @return An array of fixed-size integers
  """
  intArray = []
  bitArray = convertBytesToBits(byteArray)
  m = min(1 << d, C_PARAM_Q)
  i = 0
  while i * d < len(bitArray):
    intArray.append(0)
    for j in range(d):
      intArray[-1] += (bitArray[i * d + j] << j) % m
    i += 1
  return intArray

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################