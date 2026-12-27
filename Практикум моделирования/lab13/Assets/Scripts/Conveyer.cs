using System.Collections.Generic;
using UnityEngine;

public class Conveyer : MonoBehaviour
{
    public Material mt;
    public float textureSpeed = 10f;
    public float conveyerSpeed = 2f;

    private Vector3 direction;
    private List<GameObject> onConveyer = new List<GameObject>();

    private void FixedUpdate()
    {
        direction = this.transform.right;

        if (mt != null)
        {
            mt.mainTextureOffset = new Vector2(Time.time * textureSpeed * Time.fixedDeltaTime, 0f);
        }
        onConveyer.RemoveAll(item => item == null);
        for (int i = 0; i < onConveyer.Count; i++)
        {
            Rigidbody rb = onConveyer[i].GetComponent<Rigidbody>();
            if (rb != null)
            {
                Vector3 pos = rb.position;
                pos += direction * conveyerSpeed * Time.fixedDeltaTime;
                rb.MovePosition(pos);
            }
        }
    }

    private void OnCollisionEnter(Collision collision)
    {
        if (collision.gameObject.GetComponent<Rigidbody>() != null && !onConveyer.Contains(collision.gameObject))
        {
            onConveyer.Add(collision.gameObject);
        }
    }

    private void OnCollisionExit(Collision collision)
    {
        onConveyer.Remove(collision.gameObject);
    }
}