        super().__init__()
class ExportCompressor(LoggableMixin):
    COMPRESSED_OUTPUT_FORMAT_TYPE = 'zip'

    def __init__(self, working_directory, input_root, filename):
        super().__init__()
        self.working_directory = working_directory
        self.input_root = input_root
        self.filename = filename

    def compress(self):
        """
        Becsomagolja az aktualis munka konyvtar tartalmat egy fajlba az export konyvtarban
        :return:
        """
        final_destination = os.path.join(self.working_directory, self.filename)

        # self.logger.warning
        print('Compress %s to %s' % (
            self.input_root,
            final_destination
        ))

        shutil.make_archive(
            root_dir=self.input_root,
            format=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            base_name=final_destination,
            verbose=True
        )

        # self.logger.warning
        print('Compression took %s sec.' % (
            1
        ))


