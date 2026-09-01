from geonode.storage.manager import StorageManagerInterface
from storages.backends.s3boto3 import S3Boto3Storage


class MinioStorageManager(StorageManagerInterface):
    """
    Storage manager personalizado para GeoNode sobre Minio.
    Compatible con la interfaz esperada por geonode.storage.manager.StorageManager.
    """

    def __init__(self, **kwargs):
        self._aws = S3Boto3Storage(**kwargs)

    def delete(self, name):
        return self._aws.delete(name)

    def exists(self, name):
        return self._aws.exists(name)

    def listdir(self, path):
        return self._aws.listdir(path)

    def rmtree(self, path, ignore_errors=False):
        """
        Borra recursivamente "prefijos" en S3.
        En S3 no hay directorios reales, así que borramos objetos bajo el prefijo.
        """
        try:
            dirs, files = self.listdir(path)
        except Exception:
            if ignore_errors:
                return
            raise

        # Borra archivos del nivel actual
        for f in files:
            key = f"{path.rstrip('/')}/{f}" if path else f
            try:
                self.delete(key)
            except Exception:
                if not ignore_errors:
                    raise

        # Borra subdirectorios recursivamente
        for d in dirs:
            subpath = f"{path.rstrip('/')}/{d}" if path else d
            try:
                self.rmtree(subpath, ignore_errors=ignore_errors)
            except Exception:
                if not ignore_errors:
                    raise

    def open(self, name, mode="rb"):
        return self._aws.open(name, mode=mode)

    def path(self, name):
        """
        En S3 no hay filesystem path local.
        Devolvemos la key normalizada para mantener compatibilidad.
        """
        return self._aws._normalize_name(name)

    def save(self, name, content, max_length=None):
        # S3Boto3Storage.save sí acepta max_length en versiones recientes
        return self._aws.save(name, content, max_length=max_length)

    def url(self, name):
        # FIX del bug de AwsStorageManager original (_drx no existe)
        return self._aws.url(name)

    def size(self, name):
        return self._aws.size(name)

    def generate_filename(self, filename):
        return self._aws.generate_filename(filename)