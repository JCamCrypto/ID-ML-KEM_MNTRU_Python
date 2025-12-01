#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem

@brief        The parameters of the ID-ML-KEM_MNTRU scheme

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

from math import ceil, log, sqrt, pi

####################################################################################################

 ####   ###   #   #   ####  #####   ###   #   #  #####   ####
#      #   #  ##  #  #        #    #   #  ##  #    #    #
#      #   #  # # #   ###     #    #####  # # #    #     ###
#      #   #  #  ##      #    #    #   #  #  ##    #        #
 ####   ###   #   #  ####     #    #   #  #   #    #    ####

####################################################################################################

C_PARAM_SECURITY        =     128

C_PARAM_DSK             =      17
C_PARAM_DU              =      19
C_PARAM_DV              =       2
C_PARAM_ETA1            =       3
C_PARAM_ETA2            =       2
C_PARAM_GS_SLACK        =       1.2
C_PARAM_K               =       2
C_PARAM_N_LOG           =      10
C_PARAM_Q               = 8380417
C_PARAM_SEEDS_LEN       =      32

C_PARAM_N               = 1 << C_PARAM_N_LOG
C_PARAM_Q_LEN           = C_PARAM_Q.bit_length()
C_PARAM_MAX_GS_NORM     = C_PARAM_GS_SLACK * C_PARAM_Q**(1 / (C_PARAM_K + 1))
C_PARAM_MAX_SQ_GS_NORM  = C_PARAM_MAX_GS_NORM**2
# pylint: disable-next=line-too-long
C_PARAM_SIGMA_EXTRACT   = ceil(C_PARAM_MAX_GS_NORM / pi * sqrt(log(2 * (C_PARAM_K + 1) * C_PARAM_N * (1 + 4 * sqrt(256 << 64))) / 2))
C_PARAM_SIGMA_SETUP     = C_PARAM_MAX_GS_NORM / sqrt(C_PARAM_N)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################