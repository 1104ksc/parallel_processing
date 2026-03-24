from Bio import SeqIO


def parse_fasta(file_path: str):
    """
    FASTA 파일을 읽어서
    [{"sequence_name": ..., "sequence_text": ...}, ...] 형태로 반환
    """
    sequences = []

    for record in SeqIO.parse(file_path, "fasta"):
        sequences.append({
            "sequence_name": record.id,
            "sequence_text": str(record.seq)
        })

    return sequences