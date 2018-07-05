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


class ExportFileWriter:
    CHARACTER_ENCODING = 'utf-8'

    def __init__(self, working_directory, output_filename):
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.fh = None

    def _open_file(self, path, name, mode='x'):
        """
        Open file for export.
        :param path: Root path of the file
        :param name: File name
        :param mode: Write mode
        :return: File handler
        """
        os.makedirs(path, exist_ok=True)
        return io.open(os.path.join(path, name), mode, encoding=self.CHARACTER_ENCODING)

    def __enter__(self):
        self.fh = self._open_file(self.working_directory, self.output_filename, mode='x')
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.fh.close()
        self.fh = None
        return self

    def header(self, workstation: Workstation, measure_service: MeasureService, measure: Measure,
               measure_run: MeasureRun, antenna: Antenna):
        """
        Create export header data.
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """

        header_data = measure_service.generate_export_header(
            measure=measure,
            measure_run=measure_run,
            workstation=workstation,
            antenna=antenna
        )
        for key in header_data.keys():
            self.fh.write(
                "%s: %s\n" % (
                    header_data[key]['label'],
                    header_data[key]['value']
                )
            )
        self.fh.write("\n")
        return self

    def body(self, measure: Measure, measure_result_list: list, measure_service: MeasureService):

        """
                Adatsorok irasa fajlba
                :param file_handler: Fajl kezelo
                :param body_data: Exportalt adat torzs
                :return:
                """
        k_factor = measure.k_factor
        for measure_result in measure_result_list:
            line = measure_service.generate_export_item(
                measure_result=measure_result,
                k_factor=k_factor
            )
            print('Write body-line: %s' % line)
            self.fh.write("%s\n" % ', '.join(str(e) for e in line))
        return self

    def markers(self, measure_result: MeasureResult):
        """
        Markerek irasa fajlba
        :param file_handler: Fajl kezelo
        :param marker_data: Exportalt adat markerek
        :return:
        """
        marker_data = measure_result.effective_markers
        for marker in marker_data:
            self.fh.write("%s\n" % ', '.join([
                marker['text'],
                marker['title'],
                marker['label']
            ]))
        self.fh.write("\n")

        return self


class ExportImageFileWriter:
    EXPORT_IMAGE_EXTENSION_TYPE = 'png'

    def __init__(self, working_directory, output_filename, dpi, width, height):
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.width = width
        self.height = height
        self.dpi = dpi
        self.plt = None
        self.fig = None
        self.ax = None

    def __enter__(self):
        import matplotlib.pyplot as plt
        self.plt = plt
        fig, ax = plt.subplots()
        self.fig = fig
        self.ax = ax
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.plt.savefig(
            fname=os.path.join(self.working_directory, self.output_filename),
            format=self.EXPORT_IMAGE_EXTENSION_TYPE,
            dpi=self.dpi
        )
        self.ax = None
        self.fig = None
        self.plt = None
        return self

    def meta(self, equipment: Equipment, measure: Measure, measure_result: MeasureResult,
             measure_service: MeasureService):
        DPI = self.fig.get_dpi()
        self.fig.set_size_inches(
            float(self.width) / float(DPI),
            # float(kernel.app.config['EXPORT_RESOUTION_WIDTH']) / float(DPI),
            float(self.height) / float(DPI)
            # float(kernel.app.config['EXPORT_RESOUTION_HEIGHT']) / float(DPI)
        )

        self.ax.grid()

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']).strftime("-%Y_%m_%d-%H_%M_%S")
        self.plt.title(measure_service.graph_title(
            measure=measure,
            equipment=equipment,
            timestamp=timestamp
        ))

        self.plt.ylabel(measure_service.vertical_title)
        self.plt.xlabel(measure_service.horizontal_title)

        measure_service.apply_horizontal_axis(figurine=self.fig)
        measure_service.apply_vertical_axis(figurine=self.fig)

        return self

    def markers(self, measure_result: MeasureResult, measure_service: MeasureService):
        markers = measure_result.effective_markers
        x_markers = [measure_service.get_representable_value(p['title'], measure_result.created_at) for p in markers]
        y_markers = [measure_service.get_representable_value(p['label'], measure_result.created_at) for p in markers]
        self.ax.plot(x_markers, y_markers, 'ro', ms=5, lw=1, alpha=0.7, mfc='red')
        for index, m in enumerate(markers):
            self.ax.annotate(
                "%s \n %s \n %s" % (m['text'], m['title'], m['label']),
                xy=(x_markers[index], y_markers[index]),
                textcoords='offset points',
                xytext=(10, 10),
                horizontalalignment='left',
                verticalalignment='top',
                arrowprops=dict(
                    arrowstyle='-',
                    facecolor='black',
                    alpha=0.5
                ),
                size=10,
                bbox=dict(
                    boxstyle="square",
                    facecolor='white',
                    alpha=0.5
                ),
            )

        return self

    def plot(self, measure_result: MeasureResult, measure_service: MeasureService):
        """
                Generate figure for make image export
                :param export_path:
                :param measure_service:
                :param measure_result:
                :param measure:
                :param equipment:
                :return:
                """

        points = measure_result.visualization_data['data']

        x_values = [measure_service.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [measure_service.get_representable_value(p['y'], measure_result.created_at) for p in points]

        self.ax.plot(x_values, y_values)

        return self
