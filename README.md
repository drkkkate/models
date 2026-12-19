# Домик-гриб с розовой диско-шапкой

Модель для Blender / glTF. **Шапка Ø 1.0 м**, **высота ≈ 1.5 м**.

Основной файл: **`mushroom_disco_house.glb`**

## Импорт в Blender

`File → Import → glTF 2.0 (.glb/.gltf)` → `mushroom_disco_house.glb`

## Сборка

```bash
pip install trimesh pygltflib numpy
python generate_obj.py
```

## История версий (git)

| Коммит | Версия | Описание |
|--------|--------|----------|
| 1 | v1 | Тонкая ножка + шарообразная шапка |
| 2 | v2 | Зонтик + блеск, ниже/толще ножка |
| 3 | v3 | Сказочный коттедж: стены, окна, крыльцо, труба |
