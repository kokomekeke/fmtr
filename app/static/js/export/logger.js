class TextAreaLogger {

    constructor(setup) {
        this.textAreaElement = setup.textArea;

        this.maxRowNum = setup.maxRowNum;
     

        this.init();
    }

    init () {
        this.clear();
        console.log(`[TextAreaLogger] created...`);
    }

    print (line) {
        let temp = this.textAreaElement.value;
        temp = temp.split('\n').reverse().slice(0, this.maxRowNum).reverse();
        temp.push(line);
        this.textAreaElement.value = temp.join('\n');

        this.scrollToBottom();
    }

    clear () {
        this.textAreaElement.value = "";
    }

    scrollToBottom () {
        /* AutoScroll to bottom */
        /* FIXME: Ez a megoldas lehet hogy ForceReflow-t csinál... */
        this.textAreaElement.scrollTop = this.textAreaElement.scrollHeight;
    }
}