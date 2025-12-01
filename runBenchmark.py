#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
@brief        Benchmark the IBE scheme

@author       Julien CAM

@date         2025/08/11
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

import sys

from random import randint
from time import perf_counter as getCurrentTime

from idmlkem.encoding import decodeMasterSecretKey
from idmlkem.modfalcon.falcon.matrices import computeGramSchmidt
from idmlkem.modfalcon.mntru import buildTrapdoorFromPolynomials
from idmlkem.params import C_PARAM_N, C_PARAM_SEEDS_LEN

from idmlkem.idmlkem import IDMLKEM_Setup, IDMLKEM_Extract, IDMLKEM_Encrypt, IDMLKEM_Decrypt

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_NB_RUNS_SETUP           =   10
C_NB_RUNS_EXTRACT         =  100
C_NB_RUNS_ENCRYPT_DECRYPT = 1000

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def main(
) -> int:
  # Setup
  totalTime = 0
  for _ in range(C_NB_RUNS_SETUP):
    totalTime -= getCurrentTime()
    masterSK, masterPK = IDMLKEM_Setup()
    totalTime += getCurrentTime()
  print(f"Setup   (average running time over {C_NB_RUNS_SETUP:4} runs):",
        f"{totalTime / C_NB_RUNS_SETUP:7.3f} seconds")

  # Extract
  masterSKGramSchmidt = decodeMasterSecretKey(masterSK)
  masterSKGramSchmidt = buildTrapdoorFromPolynomials(*masterSKGramSchmidt)
  masterSKGramSchmidt = computeGramSchmidt(masterSKGramSchmidt)
  totalTime = 0
  for _ in range(C_NB_RUNS_EXTRACT):
    userPK = [randint(0, 255) for _ in range(C_PARAM_SEEDS_LEN)]
    totalTime -= getCurrentTime()
    userSK = IDMLKEM_Extract(masterSK, userPK, masterSKGramSchmidt)
    totalTime += getCurrentTime()
  print(f"Extract (average running time over {C_NB_RUNS_EXTRACT:4} runs):",
        f"{totalTime / C_NB_RUNS_EXTRACT:7.3f} seconds")

  # Encrypt/Decrypt
  totalTimeEncrypt = 0
  totalTimeDecrypt = 0
  for _ in range(C_NB_RUNS_ENCRYPT_DECRYPT):
    message = [randint(0, 255) for _ in range(C_PARAM_N // 8)]
    t1 = getCurrentTime()
    ciphertext = IDMLKEM_Encrypt(masterPK, userPK, message)
    t2 = getCurrentTime()
    IDMLKEM_Decrypt(userSK, ciphertext)
    t3 = getCurrentTime()
    totalTimeEncrypt += t2 - t1
    totalTimeDecrypt += t3 - t2
  print(f"Encrypt (average running time over {C_NB_RUNS_ENCRYPT_DECRYPT:4} runs):",
        f"{totalTimeEncrypt / C_NB_RUNS_ENCRYPT_DECRYPT:7.3f} seconds")
  print(f"Decrypt (average running time over {C_NB_RUNS_ENCRYPT_DECRYPT:4} runs):",
        f"{totalTimeDecrypt / C_NB_RUNS_ENCRYPT_DECRYPT:7.3f} seconds")

  return 0

if "__main__" == __name__:
  sys.exit(main())

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################