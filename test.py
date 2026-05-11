def map_gray(gray,min_gray,max_gray,max_out):
    return (gray -min_gray) / (max_gray-min_gray) * max_out

print(map_gray(3500,228,3529,60))
print("hello world")