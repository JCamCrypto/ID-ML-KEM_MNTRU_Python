#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        Conversions between bit and byte arrays

@author       Julien CAM

@date         2024/06/20
"""

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def convertBitsToBytes(
  bitArray              : list[int]
) -> list[int]:
  """
  Convert a bit array whose length is a multiple of 8 into a byte array

  @ref    FIPS 203, Algorithm 3

  @param  bitArray      [in]  (list[int]) A variable-length array of bits

  @return An array of bytes
  """
  byteArray = [0 for _ in range(len(bitArray) // 8)]
  for i, bit in enumerate(bitArray):
    byteArray[i // 8] += bit << (i % 8)
  return byteArray

def convertBytesToBits(
  byteArray             : list[int]
) -> list[int]:
  """
  Convert a byte array into a bit array

  @ref    FIPS 203, Algorithm 4

  @param  bytesArray    [in]  (list[int]) A variable-length array of bytes

  @return An array of bits
  """
  bitArray = []
  for byte in byteArray:
    for _ in range(8):
      bitArray.append(byte % 2)
      byte >>= 1
  return bitArray

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################