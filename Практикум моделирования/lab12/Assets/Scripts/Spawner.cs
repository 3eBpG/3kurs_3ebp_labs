using UnityEngine;

public class Spawner : MonoBehaviour
{
    public GameObject[] details;       // массив префабов деталей
    public GameObject[] spawnPoints;   // массив точек генерации
    public float timeBtwSpawns = 2f;   // интервал между спавнами (сек)

    private int rand;
    private int randPosition;
    private float tempTime;

    void Start()
    {
        tempTime = timeBtwSpawns;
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
            tempTime = timeBtwSpawns;
        }
        else
        {
            tempTime -= Time.deltaTime;
        }
    }
}