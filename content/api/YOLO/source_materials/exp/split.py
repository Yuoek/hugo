import os
import random
import shutil

# 这里改成你的路径
root = r"F:\yolo_label_project\detect_datasets"
img_dir = os.path.join(root, "images")
label_dir = os.path.join(root, "labels")

train_img = os.path.join(img_dir, "train")
val_img = os.path.join(img_dir, "val")
train_label = os.path.join(label_dir, "train")
val_label = os.path.join(label_dir, "val")

# 创建文件夹
for p in [train_img,val_img,train_label,val_label]:
    os.makedirs(p, exist_ok=True)

# 8:2划分
split_rate = 0.8
img_list = [f for f in os.listdir(img_dir) if f.endswith((".jpg",".jpeg",".png"))]
random.shuffle(img_list)
split_idx = int(len(img_list)*split_rate)

train_set = img_list[:split_idx]
val_set = img_list[split_idx:]

def copy_files(filelist, target_img, target_label):
    for fname in filelist:
        name_no_ext = os.path.splitext(fname)[0]
        src_img = os.path.join(img_dir, fname)
        src_label = os.path.join(label_dir, name_no_ext+".txt")
        shutil.copy(src_img, os.path.join(target_img, fname))
        if os.path.exists(src_label):
            shutil.copy(src_label, os.path.join(target_label, name_no_ext+".txt"))

copy_files(train_set, train_img, train_label)
copy_files(val_set, val_img, val_label)
print(f"训练集：{len(train_set)}，验证集：{len(val_set)}")
