#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test ML-KEM's component IND-CPA Public Key Encryption scheme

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

from ..mlkem.pke import PKE_KeyGen, PKE_Encrypt, PKE_Decrypt

from ..params import C_PARAM_N

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testPKE(
  verbose               : bool    = False
)-> tuple[int, int]:
  """
  Test the PKE scheme at the core of ML-KEM

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for _ in range(10):
    d = [randint(0, 255) for _ in range(32)]
    encryptionKey, decryptionKey = PKE_KeyGen(d)
    for _ in range(10):
      message = [randint(0, 255) for _ in range(C_PARAM_N >> 3)]
      r = [randint(0, 255) for _ in range(32)]
      ciphertext = PKE_Encrypt(encryptionKey, message, r)
      decrypted = PKE_Decrypt(decryptionKey, ciphertext)
      target += 1
      if message == decrypted:
        nbCorrect += 1
      elif verbose:
        print("The K-PKE decrypted message is not the original one")
        print(f" | Message    = {message}")
        print(f" | Decrypted  = {decrypted}")
        print(f" | Ciphertext = {ciphertext}")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test ML-KEM's component IND-CPA Public Key Encryption scheme

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = testPKE(verbose)
  # Results
  if nbCorrect == target:
    print(f"The PKE scheme is consistent ({target} tests have passed).")
  else:
    print("The PKE scheme is not consistent:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################