#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem

@brief        The ID-ML-KEM_MNTRU scheme

@author       Julien CAM

@date         2024/10/22
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from math import sqrt
from random import randint

from .mldsa.polynomials import subtractPolynomials, applyNTT, inverseNTT, multiplyNTTs

from .mlkem.encoding import encodeIntsToBytes, decodeBytesToInts
from .mlkem.pke import PKE_Encrypt_Internal, PKE_Decrypt
from .mlkem.randomness import sampleNTT

from .modfalcon.falcon.polynomials import computeInverseOfNTT
from .modfalcon.falcon.randomness import sampleGaussianLatticeVector, samplePolyCGD

from .modfalcon.mntru import buildTrapdoorFromPolynomials, checkGramSchmidtNorm, solveMNTRUEquation

from .encoding import encodeMasterSecretKey, decodeMasterSecretKey

from .params import (
  C_PARAM_K, C_PARAM_N, C_PARAM_Q_LEN,
  C_PARAM_SIGMA_SETUP, C_PARAM_SIGMA_EXTRACT
)

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

# pylint: disable-next=invalid-name
def IDMLKEM_Setup(
) -> tuple[list[int], list[int]]:
  """
  Generate a master key pair

  @return A tuple (Master secret key, Master public key)
  """
  f = [[[] for _ in range(C_PARAM_K)] for _ in range(C_PARAM_K)]
  g = [[] for _ in range(C_PARAM_K)]

  while True:
    # Sample the coefficients of f and g from polynomial Gaussian distributions
    for j in range(C_PARAM_K):
      sigma = C_PARAM_SIGMA_SETUP / sqrt(C_PARAM_K + 1 - j)
      g[j] = samplePolyCGD(sigma)
      for i in range(C_PARAM_K):
        f[i][j] = samplePolyCGD(sigma)

    # If f is not invertible, restart the key generation
    ff = [[applyNTT(poly) for poly in row] for row in f]
    # f is invertible if, and only if its determinant is invertible
    if 2 == C_PARAM_K:
      # f = [a  b]   =>   det(f) = a * d - b * c
      #     [c  d]
      detF = subtractPolynomials(multiplyNTTs(ff[0][0], ff[1][1]), multiplyNTTs(ff[0][1], ff[1][0]))
    else:
      raise NotImplementedError(
        f"Cannot compute the determinant of a matrix of size {C_PARAM_K}"
      )
    try:
      detF = computeInverseOfNTT(detF)
    except ValueError:
      continue

    # If the GS norm is too large, restart the key generation
    if not checkGramSchmidtNorm(f, g):
      continue

    # If this MNTRU equation has no solution, restart the key generation
    try:
      bigF, bigG = solveMNTRUEquation(f, g)
    except ValueError:
      continue

    # Compute h = inv(transpose(f)) * g mod q
    if 2 == C_PARAM_K:
      # f = [a  b]   =>   transpose(f) = [a  c]   =>   inv(transpose(f)) = __1__  * [ d  -c]
      #     [c  d]                       [b  d]                            det(f)   [-b   a]
      gg = [applyNTT(poly) for poly in g]
      # h = __1__  * [ f[1][1]  -f[1][0]] * [g[0]] = __1__  * [f[1][1] * g[0] - f[1][0] * g[1]]
      #     det(f)   [-f[0][1]   f[0][0]]   [g[1]]   det(f)   [f[0][0] * g[1] - f[0][1] * g[0]]
      h = [
        subtractPolynomials(multiplyNTTs(ff[1][1], gg[0]), multiplyNTTs(ff[1][0], gg[1])),
        subtractPolynomials(multiplyNTTs(ff[0][0], gg[1]), multiplyNTTs(ff[0][1], gg[0]))
      ]
    else:
      raise NotImplementedError(
        f"Cannot compute the inverse of a matrix of size {C_PARAM_K}"
      )
    h = [multiplyNTTs(poly, detF) for poly in h]

    # Encode the keys as byte-arrays
    masterSK = encodeMasterSecretKey(f, g, bigF, bigG)
    masterPK = []
    for poly in h:
      masterPK += encodeIntsToBytes(C_PARAM_Q_LEN, poly)
    return (masterSK, masterPK)

# pylint: disable-next=invalid-name
def IDMLKEM_Extract(
  masterSK              : list[int],
  userPK                : list[int],
  masterSkGSO           : list[list[float]] = None
) -> list[int]:
  """
  Generate a user secret key associated with a given user public key

  @param  masterSK      [in]  (list[int])         The master secret key of the PKG
  @param  userPK        [in]  (list[int])         The user public key for which we want a secret key
  @option masterSkGSO   [in]  (list[list[float]]) The Gram-Schmidt orthogonalization of masterSK

  @return A user secret key associated with the given user public key
  """
  f, g, bigF, bigG = decodeMasterSecretKey(masterSK)
  masterSK = buildTrapdoorFromPolynomials(f, g, bigF, bigG)

  # Complete the user public key with zeros (it should have size (k+1)*n)
  target = inverseNTT(sampleNTT(userPK + [0, 0])) + [0 for _ in range(C_PARAM_K * C_PARAM_N)]
  # Sample a lattice element from a Gaussian distribution
  c = sampleGaussianLatticeVector(masterSK, target, C_PARAM_SIGMA_EXTRACT, masterSkGSO)
  # Define the secret as the difference between the target and the lattice element
  intUserSK = [x - y for x, y in zip(target, c)]
  # Convert the resulting list of (k+1)*n integers into a list of k+1 polynomials of degree n
  # Only keep the k last polynomials, apply NTT and serialize the result
  userSK = []
  for i in range(1, C_PARAM_K + 1):
    temp = intUserSK[i * C_PARAM_N: (i + 1) * C_PARAM_N]
    temp = applyNTT(temp)
    userSK += encodeIntsToBytes(C_PARAM_Q_LEN, temp)
  return userSK

# pylint: disable-next=invalid-name
def IDMLKEM_Encrypt(
  masterPK              : list[int],
  userPK                : list[int],
  message               : list[int]
) -> list[int]:
  """
  Use the user and master public keys to generate a shared key and an associated ciphertext

  @param  masterPK      [in]  (list[int]) The master public key
  @param  userPK        [in]  (list[int]) The user public key
  @param  message       [in]  (list[int]) The array of (C_PARAM_N / 8) bytes to encrypt

  @return A ciphertext encrypting the given message under the given public keys
  """
  # The first row of the public matrix is masterPK, the others are 0
  lengthOfOneEntry = C_PARAM_Q_LEN * C_PARAM_N // 8
  encryptionKeyAA = [
    [
      decodeBytesToInts(C_PARAM_Q_LEN, masterPK[i * lengthOfOneEntry: (i + 1) * lengthOfOneEntry])
      for i in range(C_PARAM_K)
    ]
  ]
  for _ in range(1, C_PARAM_K):
    encryptionKeyAA.append([[0 for _ in range(C_PARAM_N)] for _ in range(C_PARAM_K)])
  # The first element of the public vector is NTT(userPK), the others are 0
  encryptionKeyTT = [sampleNTT(userPK + [0, 0])]
  for _ in range(1, C_PARAM_K):
    encryptionKeyTT.append([0 for _ in range(C_PARAM_N)])
  # Generate a random seed which PKE can derive pseudo-randomness from
  randomSeed = [randint(0, 255) for _ in range(32)]
  return PKE_Encrypt_Internal(encryptionKeyAA, encryptionKeyTT, message, randomSeed)

# pylint: disable-next=invalid-name
def IDMLKEM_Decrypt(
  userSK                : list[int],
  ciphertext            : list[int]
) -> list[int]:
  """
  Use the user secret key to produce a shared key from a ciphertext

  @param  userSK        [in]  (list[int]) The user secret key
  @param  ciphertext    [in]  (list[int]) The ciphertext to decrypt

  @return An array of bytes representing the decrypted message
  """
  return PKE_Decrypt(userSK, ciphertext)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################