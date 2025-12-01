#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the conversions between bit and byte arrays

@author       Julien CAM

@date         2024/08/29
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint

from ..mlkem.binary import convertBitsToBytes, convertBytesToBits

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testBitToByteToBit(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Check that converting a bit array to a byte array and back give the original array

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    length = randint(1, 512) << 3
    bitArray1 = [randint(0, 1) for _ in range(length)]
    byteArray = convertBitsToBytes(bitArray1)
    bitArray2 = convertBytesToBits(byteArray)
    if bitArray1 == bitArray2:
      nbCorrect += 1
    elif verbose:
      print("Failed binary conversion (bits->bytes->bits):")
      print(f" | bitArray1 = {bitArray1}")
      print(f" | bitArray2 = {bitArray2}")
      print(f" | byteArray = {byteArray}")
  return (nbCorrect, target)

def testByteToBitToByte(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Check that converting a byte array to a bit array and back give the original array

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    length = randint(1, 512)
    byteArray1  = [randint(0, 255) for _ in range(length)]
    bitArray    = convertBytesToBits(byteArray1)
    byteArray2  = convertBitsToBytes(bitArray)
    if byteArray1 == byteArray2:
      nbCorrect += 1
    elif verbose:
      print("Failed binary conversion (bytes->bits->bytes):")
      print(f" | byteArray1 = {byteArray1}")
      print(f" | byteArray2 = {byteArray2}")
      print(f" | bitArray   = {bitArray}")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the conversions between bit and byte arrays

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = 0, 0
  t1, t2 = testBitToByteToBit(verbose)
  nbCorrect += t1
  target    += t2
  t1, t2 = testByteToBitToByte(verbose)
  nbCorrect += t1
  target    += t2
  # Results
  if nbCorrect == target:
    print(f"The binary conversion functions are consistent ({target} tests have passed).")
  else:
    print("The binary conversion functions are not consistent:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################