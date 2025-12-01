#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the ID-ML-KEM_MNTRU scheme

@author       Julien CAM

@date         2024/10/28
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint

from ..encoding import decodeMasterSecretKey
from ..modfalcon.falcon.matrices import computeGramSchmidt
from ..modfalcon.mntru import buildTrapdoorFromPolynomials

from ..idmlkem import IDMLKEM_Setup, IDMLKEM_Extract, IDMLKEM_Encrypt, IDMLKEM_Decrypt

from ..params import C_PARAM_N, C_PARAM_SEEDS_LEN

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_NB_MASTER_KEY_PAIRS = 1
C_NB_USER_KEY_PAIRS   = 3
C_NB_MESSAGES         = 1000

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def testUserKeyPair(
  masterPK              : list[list[int]],
  userSK                : list[int],
  userPK                : list[int],
  verbose               : bool              = False
) -> tuple[int, int]:
  """
  Perform tests on a given user key pair

  @param  masterPK      [in]  (list[list[int]]) The master public key
  @param  userSK        [in]  (list[int])       The user secret key
  @param  userPK        [in]  (list[int])       The user public key
  @option verbose       [in]  (bool)            Whether to print the failing computations

  @return The number of correct tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for _ in range(C_NB_MESSAGES):
    # Generate a random message, and encrypt then decrypt it
    message     = [randint(0, 255) for _ in range(C_PARAM_N // 8)]
    ciphertext  = IDMLKEM_Encrypt(masterPK, userPK, message)
    decrypted   = IDMLKEM_Decrypt(userSK, ciphertext)
    # Check that the decrypted message is the original one
    target += 1
    if message == decrypted:
      nbCorrect += 1
    elif verbose:
      print("The ID-ML-KEM decrypted message is not the original one")
      print(f" | Message    = {message}")
      print(f" | Decrypted  = {decrypted}")
      print(f" | Ciphertext = {ciphertext}")
  return (nbCorrect, target)

def testMasterKeyPair(
  masterSK              : list[list[int]],
  masterPK              : list[list[int]],
  verbose               : bool              = False
) -> tuple[int, int]:
  """
  Perform tests on a given master key pair

  @param  masterSK      [in]  (list[list[int]]) The master secret key
  @param  masterPK      [in]  (list[list[int]]) The master public key
  @option verbose       [in]  (bool)            Whether to print the failing computations

  @return The number of correct tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  masterSKGramSchmidt = decodeMasterSecretKey(masterSK)
  masterSKGramSchmidt = buildTrapdoorFromPolynomials(*masterSKGramSchmidt)
  masterSKGramSchmidt = computeGramSchmidt(masterSKGramSchmidt)
  for _ in range(C_NB_USER_KEY_PAIRS):
    # Generate a random user public key, extract a user secret key and perform tests on it
    userPK = [randint(0, 255) for _ in range(C_PARAM_SEEDS_LEN)]
    userSK = IDMLKEM_Extract(masterSK, userPK, masterSKGramSchmidt)
    t1, t2 = testUserKeyPair(masterPK, userSK, userPK, verbose)
    nbCorrect += t1
    target    += t2
  return (nbCorrect, target)

def testIDMLKEM(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the public functions of ID-ML-KEM_MNTRU

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of correct tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for _ in range(C_NB_MASTER_KEY_PAIRS):
    masterSK, masterPK = IDMLKEM_Setup()
    t1, t2 = testMasterKeyPair(masterSK, masterPK, verbose)
    nbCorrect += t1
    target    += t2
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test the ID-ML-KEM_MNTRU scheme

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = 0, 0
  t1, t2 = testIDMLKEM(verbose)
  nbCorrect += t1
  target    += t2
  # Results
  if nbCorrect == target:
    print(f"The ID-ML-KEM scheme is consistent ({target} tests have passed).")
  else:
    print("The ID-ML-KEM scheme is not consistent:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################