import numpy as np


def inverse_dist_sq(v1: list[float], v2: list[float]):
    return 1 / np.sum((np.array(v1) - np.array(v2)) ** 2)


def softmax(weights):
    exp_weights = np.exp(weights)
    return exp_weights / np.sum(exp_weights)
