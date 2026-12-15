def average(values):
    if not values:
        return 0.0
    return sum(values) / len(values)


def histogram(values, low, high, bins=10):
    """Count how many values fall into each of `bins` equal-sized buckets."""
    counts = [0] * bins
    width = (high - low) / bins
    for value in values:
        index = int((value - low) / width)
        index = max(0, min(bins - 1, index))  # keep edge values inside
        counts[index] += 1
    return counts


