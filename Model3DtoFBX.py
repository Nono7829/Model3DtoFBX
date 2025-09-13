#!/usr/bin/env python3
"""
Script de conversion automatique de fichiers
- Remplace les espaces par des underscores dans les noms de fichiers
- Convertit les modèles 3D en .fbx (utilise Blender en ligne de commande)
- Convertit les images en .png
"""

import os
import subprocess
import shutil
from pathlib import Path
from PIL import Image

def check_blender_installation():
    """Vérifie si Blender est installé et accessible via ligne de commande"""
    # D'abord essayer la commande blender dans le PATH
    try:
        result = subprocess.run(['blender', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Blender trouvé dans le PATH système")
            return "blender"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    # Essayer avec les chemins par défaut sur Windows (Blender 4.4 en priorité)
    blender_paths = [
        "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe",
        "C:\\Program Files\\Blender Foundation\\Blender 4.3\\blender.exe",
        "C:\\Program Files\\Blender Foundation\\Blender 4.2\\blender.exe",
        "C:\\Program Files\\Blender Foundation\\Blender 4.1\\blender.exe",
        "C:\\Program Files\\Blender Foundation\\Blender 4.0\\blender.exe",
        "C:\\Program Files\\Blender Foundation\\Blender 3.6\\blender.exe",
    ]
    
    for blender_path in blender_paths:
        if os.path.exists(blender_path):
            try:
                result = subprocess.run([blender_path, '--version'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    version_info = result.stdout.split('\n')[0] if result.stdout else "Version inconnue"
                    print(f"✅ Blender trouvé: {version_info}")
                    return blender_path
            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue
    
    return False

def install_requirements():
    """Vérifie et installe les dépendances nécessaires"""
    try:
        from PIL import Image
    except ImportError as e:
        print(f"Dépendance manquante: {e}")
        print("Installez les dépendances avec:")
        print("pip install pillow")
        return False
    return True

def rename_files_with_spaces(directory):
    """Remplace les espaces par des underscores dans tous les noms de fichiers"""
    print("🔄 Renommage des fichiers avec des espaces...")
    renamed_count = 0
    
    # Parcourir de bas en haut pour éviter les problèmes avec les dossiers
    for root, dirs, files in os.walk(directory, topdown=False):
        # Renommer les fichiers
        for file in files:
            if ' ' in file:
                old_path = os.path.join(root, file)
                new_name = file.replace(' ', '_')
                new_path = os.path.join(root, new_name)
                
                try:
                    os.rename(old_path, new_path)
                    print(f"  ✅ Renommé: {file} → {new_name}")
                    renamed_count += 1
                except Exception as e:
                    print(f"  ❌ Erreur lors du renommage de {file}: {e}")
        
        # Renommer les dossiers
        for dir_name in dirs:
            if ' ' in dir_name:
                old_dir_path = os.path.join(root, dir_name)
                new_dir_name = dir_name.replace(' ', '_')
                new_dir_path = os.path.join(root, new_dir_name)
                
                try:
                    os.rename(old_dir_path, new_dir_path)
                    print(f"  ✅ Dossier renommé: {dir_name} → {new_dir_name}")
                    renamed_count += 1
                except Exception as e:
                    print(f"  ❌ Erreur lors du renommage du dossier {dir_name}: {e}")
    
    print(f"📊 {renamed_count} éléments renommés\n")

def create_blender_script():
    """Crée un script Blender optimisé pour la version 4.4"""
    script_content = '''
import bpy
import sys
import os

# Récupérer les arguments
if len(sys.argv) < 2:
    print("Arguments manquants")
    sys.exit(1)

input_file = sys.argv[-2]
output_file = sys.argv[-1]

print(f"Conversion: {input_file} -> {output_file}")

# Nettoyer la scène complètement
bpy.ops.wm.read_factory_settings(use_empty=True)

# Supprimer tous les objets de la scène
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

try:
    # Importer le fichier selon son extension
    file_ext = os.path.splitext(input_file)[1].lower()
    
    if file_ext == '.obj':
        # Import OBJ avec les paramètres optimaux pour Blender 4.4
        bpy.ops.wm.obj_import(filepath=input_file)
        print("Import OBJ réussi")
        
    elif file_ext == '.dae':
        # Import Collada
        bpy.ops.wm.collada_import(filepath=input_file)
        print("Import DAE/Collada réussi")
        
    elif file_ext in ['.glb', '.gltf']:
        # Import glTF 2.0 (natif dans Blender 4.4)
        bpy.ops.import_scene.gltf(filepath=input_file)
        print("Import glTF/GLB réussi")
        
    elif file_ext == '.ply':
        # Import PLY
        bpy.ops.wm.ply_import(filepath=input_file)
        print("Import PLY réussi")
        
    elif file_ext == '.stl':
        # Import STL
        bpy.ops.wm.stl_import(filepath=input_file)
        print("Import STL réussi")
        
    else:
        print(f"Format non supporté: {file_ext}")
        sys.exit(1)
    
    # Vérifier qu'il y a des objets dans la scène
    if len(bpy.context.scene.objects) == 0:
        print("Aucun objet importé")
        sys.exit(1)
    
    # Sélectionner tous les objets pour l'export
    bpy.ops.object.select_all(action='SELECT')
    
    # Export FBX avec les meilleurs paramètres pour Blender 4.4
    bpy.ops.export_scene.fbx(
        filepath=output_file,
        use_selection=False,
        use_active_collection=False,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_NONE',
        use_space_transform=True,
        bake_space_transform=False,
        object_types={'ARMATURE', 'CAMERA', 'EMPTY', 'LIGHT', 'MESH', 'OTHER'},
        use_mesh_modifiers=True,
        use_mesh_modifiers_render=True,
        mesh_smooth_type='OFF',
        use_subsurf=False,
        use_mesh_edges=False,
        use_tspace=False,
        use_triangles=False,
        use_custom_props=False,
        add_leaf_bones=True,
        primary_bone_axis='Y',
        secondary_bone_axis='X',
        use_armature_deform_only=False,
        armature_nodetype='NULL',
        bake_anim=True,
        bake_anim_use_all_bones=True,
        bake_anim_use_nla_strips=True,
        bake_anim_use_all_actions=True,
        bake_anim_force_startend_keying=True,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=1.0,
        path_mode='AUTO',
        embed_textures=False,
        batch_mode='OFF',
        use_batch_own_dir=True,
        use_metadata=True,
    )
    
    print(f"Export FBX réussi vers: {output_file}")
    
except Exception as e:
    print(f"Erreur lors de la conversion: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
'''
    
    script_path = "convert_to_fbx_v44.py"
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(script_content)
    return script_path

def convert_3d_models_to_fbx(directory, blender_path):
    """Convertit tous les modèles 3D en .fbx en utilisant Blender"""
    print("🎲 Conversion des modèles 3D en .fbx...")
    
    if not blender_path:
        print("  ❌ Blender n'est pas installé ou introuvable")
        print("  💡 Installez Blender depuis https://www.blender.org/download/")
        print("  💡 Ou ajoutez Blender au PATH système")
        return
    
    # Extensions de modèles 3D supportées
    model_extensions = {'.obj', '.dae', '.gltf', '.glb', '.ply', '.stl'}
    converted_count = 0
    
    # Créer le script Blender
    script_path = create_blender_script()
    
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                file_path = Path(os.path.join(root, file))
                extension = file_path.suffix.lower()
                
                if extension in model_extensions:
                    fbx_path = file_path.with_suffix('.fbx')
                    
                    # Si le fichier .fbx existe déjà, passer
                    if fbx_path.exists():
                        print(f"  ⏭️  {file} → .fbx existe déjà")
                        continue
                    
                    try:
                        # Construire la commande Blender
                        if isinstance(blender_path, str) and blender_path != True:
                            blender_cmd = blender_path
                        else:
                            blender_cmd = "blender"
                        
                        cmd = [
                            blender_cmd,
                            "--background",
                            "--python", script_path,
                            "--", str(file_path), str(fbx_path)
                        ]
                        
                        # Exécuter la conversion avec plus d'informations de debug
                        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                        
                        if result.returncode == 0 and fbx_path.exists():
                            # Vérifier que le fichier FBX n'est pas vide
                            if fbx_path.stat().st_size > 0:
                                # Supprimer le fichier original
                                os.remove(str(file_path))
                                print(f"  ✅ Converti: {file} → {fbx_path.name}")
                                converted_count += 1
                            else:
                                print(f"  ❌ Fichier FBX vide pour {file}")
                                if fbx_path.exists():
                                    os.remove(str(fbx_path))
                        else:
                            print(f"  ❌ Échec conversion de {file}")
                            if result.stdout:
                                print(f"    Sortie: {result.stdout.strip()}")
                            if result.stderr:
                                print(f"    Erreur: {result.stderr.strip()}")
                        
                    except subprocess.TimeoutExpired:
                        print(f"  ⏱️  Timeout lors de la conversion de {file}")
                    except Exception as e:
                        print(f"  ❌ Erreur lors de la conversion de {file}: {e}")
    
    finally:
        # Nettoyer le script temporaire
        if os.path.exists(script_path):
            os.remove(script_path)
    
    print(f"📊 {converted_count} modèles 3D convertis\n")

def convert_images_to_png(directory):
    """Convertit toutes les images en .png"""
    print("🖼️  Conversion des images en .png...")
    
    # Extensions d'images supportées
    image_extensions = {'.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.ico'}
    converted_count = 0
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = Path(os.path.join(root, file))
            extension = file_path.suffix.lower()
            
            if extension in image_extensions:
                png_path = file_path.with_suffix('.png')
                
                # Si le fichier .png existe déjà, passer
                if png_path.exists():
                    print(f"  ⏭️  {file} → .png existe déjà")
                    continue
                
                try:
                    # Ouvrir l'image
                    with Image.open(str(file_path)) as img:
                        # Convertir en RGBA si nécessaire pour PNG
                        if img.mode in ('RGBA', 'LA', 'P'):
                            img = img.convert('RGBA')
                        else:
                            img = img.convert('RGB')
                        
                        # Sauvegarder en PNG
                        img.save(str(png_path), 'PNG')
                    
                    # Supprimer le fichier original
                    os.remove(str(file_path))
                    
                    print(f"  ✅ Converti: {file} → {png_path.name}")
                    converted_count += 1
                    
                except Exception as e:
                    print(f"  ❌ Erreur lors de la conversion de {file}: {e}")
    
    print(f"📊 {converted_count} images converties\n")

def convert_with_simple_fallback(directory):
    """Solution de fallback simple pour les modèles 3D"""
    print("🔧 Conversion simplifiée (copie avec extension .fbx)...")
    
    model_extensions = {'.obj', '.dae', '.gltf', '.glb', '.ply', '.stl'}
    converted_count = 0
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = Path(os.path.join(root, file))
            extension = file_path.suffix.lower()
            
            if extension in model_extensions:
                fbx_path = file_path.with_suffix('.fbx')
                
                if fbx_path.exists():
                    print(f"  ⏭️  {file} → .fbx existe déjà")
                    continue
                
                try:
                    # Simple copie avec nouvelle extension
                    shutil.copy2(str(file_path), str(fbx_path))
                    os.remove(str(file_path))
                    
                    print(f"  ✅ Renommé: {file} → {fbx_path.name}")
                    converted_count += 1
                    
                except Exception as e:
                    print(f"  ❌ Erreur: {e}")
    
    print(f"📊 {converted_count} modèles 3D traités\n")

def main():
    """Fonction principale"""
    print("🚀 Script de conversion de fichiers (Version améliorée)")
    print("=" * 60)
    
    # Vérifier les dépendances
    if not install_requirements():
        return
    
    # Vérifier Blender
    blender_path = check_blender_installation()
    if not blender_path:
        print("⚠️  Blender non trouvé. Les modèles 3D seront juste renommés avec l'extension .fbx")
        print("   Pour une vraie conversion, installez Blender depuis https://www.blender.org/")
        use_blender = False
    else:
        print("✅ Blender trouvé - Conversion réelle des modèles 3D possible")
        use_blender = True
    
    # Demander le répertoire à traiter
    while True:
        directory = input("\n📁 Entrez le chemin du répertoire à traiter: ").strip().strip('"')
        
        if not directory:
            print("❌ Veuillez entrer un chemin valide")
            continue
            
        if not os.path.exists(directory):
            print(f"❌ Le répertoire '{directory}' n'existe pas")
            continue
            
        if not os.path.isdir(directory):
            print(f"❌ '{directory}' n'est pas un répertoire")
            continue
            
        break
    
    print(f"\n📂 Traitement du répertoire: {directory}")
    print("=" * 60)
    
    try:
        # Étape 1: Renommer les fichiers avec des espaces
        rename_files_with_spaces(directory)
        
        # Étape 2: Convertir les modèles 3D
        if use_blender:
            convert_3d_models_to_fbx(directory, blender_path)
        else:
            print("Voulez-vous procéder au renommage simple des modèles 3D? (o/n): ", end="")
            choice = input().lower().strip()
            if choice in ['o', 'oui', 'y', 'yes']:
                convert_with_simple_fallback(directory)
            else:
                print("🚫 Conversion des modèles 3D ignorée")
        
        # Étape 3: Convertir les images en .png
        convert_images_to_png(directory)
        
        print("🎉 Traitement terminé avec succès!")
        
    except KeyboardInterrupt:
        print("\n⚠️  Traitement interrompu par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")

if __name__ == "__main__":
    main()