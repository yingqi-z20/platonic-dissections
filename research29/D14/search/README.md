# D14 搜索重建

这里是寻找正证书的代码。上级的正式核验器不导入这里的任何程序。它从每条证书重建实际点集，并独立枚举所有半空间可能区域。搜索失败或达到结点上限不承担排除证明。

在本目录中，使用 Python 3.10 以上和 C++17。在初始没有本地 `.z` 的搜索目录执行

~~~sh
clang++ -O3 -std=c++17 ../../../golden/small/batch14.cpp -o batch14
python3 -B build.py 3500 slab
python3 -B build.py 5000 arms start center cap
python3 -B build.py 100000 center cap
python3 -B finish.py
python3 -B ../check_d14.py --cert-dir .
~~~

产物放在本目录，已有本地证书会被用作断点。上一级的正式证书始终由核验器只读使用。建议在保留相同目录深度的全新副本中重建。若使用不同的 C++ 标准库，随机打乱次序可能不同，应以最末的独立检查为准。[本次从零开始的日志](logs/rebuild.log)里，第一轮常规短层和外 L 形都填满，中心剩两张，顶端剩十四张。提高结点限额后仅顶端 62、205 两张仍缺，最后由 `finish.py` 补齐。重新生成的五个文件与正式证书逐字节相同。

* [geometry14.py](geometry14.py) 用整数对表示二次域，生成参数分段与实铺目标。
* [build.py](build.py) 组织批量搜索，优先拆分较大的短层，对有效记录直接还原坐标检查。
* [finish.py](finish.py) 对剩余顶端的轴序、输出和搜索行序改变取法。
* 其余程序是选择接口族、试探截口和调用已有精确覆盖程序的辅助代码。部分早期选型使用浮点筛查，全部入证的区域都经过独立精确枚举。早期过程日志在 [logs](logs/)。

## 正二十面体的小尺度证书

同一可执行文件还可用于重建 I14、I28 的小尺度解。执行

~~~sh
python3 -B partition13.py
python3 -B export_ico.py
~~~

第一步找 $S_{13}$ 的拆法，第二步读取 [S13splitpermute.json](S13splitpermute.json) 及旧图库，导出本地 `I14.json.z`、`I28.json.z`。正式版见 [ico](../ico/)。`small20.py` 另有 $N=21$ 的早期拆分。小尺度正式版不用这份表。
