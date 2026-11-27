"""Phase 2a: parcel prioritisation. Merge sort is used in the pipeline because it is
O(n log n) in every case and STABLE (ties keep input order). Quick and insertion
sort are included for the runtime comparison."""


def parcel_key(p):
    # earliest deadline first, then highest priority, then lightest
    return (p.deadline, -p.priority, p.weight)


def merge_sort(items, key=parcel_key):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left, right = merge_sort(items[:mid], key), merge_sort(items[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):     # <= keeps stability
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def quick_sort(items, key=parcel_key):
    if len(items) <= 1:
        return list(items)
    pivot = key(items[len(items) // 2])
    less = [x for x in items if key(x) < pivot]
    same = [x for x in items if key(x) == pivot]
    more = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + same + quick_sort(more, key)


def insertion_sort(items, key=parcel_key):
    a = list(items)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a
