using UnityEngine;

public class Spawner : MonoBehaviour
{
    public GameObject[] details;
    public GameObject[] spawnPoints;
    public float timeBtwSpawns = 3f;

    public FailZone fz;
    public float failDetailPr;

    private int rand;
    private int randPosition;
    private float tempTime;
    private int detailCount;

    void Start()
    {
        tempTime = timeBtwSpawns;
        failDetailPr = 0f;
        detailCount = 0;
    }

    void Update()
    {
        if (details == null || details.Length == 0 || spawnPoints == null || spawnPoints.Length == 0)
            return;

        if (tempTime <= 0f)
        {
            rand = Random.Range(0, details.Length);
            randPosition = Random.Range(0, spawnPoints.Length);

            Instantiate(details[rand], spawnPoints[randPosition].transform.position, Quaternion.identity);

            if (details[rand].CompareTag("Detail_1"))
            {
                detailCount++;
            }

            tempTime = timeBtwSpawns;
        }
        else
        {
            tempTime -= Time.deltaTime;
        }

        // Обновляем процент «необслуженных» деталей
        if (detailCount != 0 && fz != null)
        {
            failDetailPr = ((float)fz.failDetail / (float)detailCount) * 100f;
        }
    }
}